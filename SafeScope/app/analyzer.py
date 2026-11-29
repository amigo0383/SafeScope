from __future__ import annotations

import json
from typing import Any

import requests

from .config import DEFAULT_ENDPOINT, DEFAULT_MODEL, REQUEST_TIMEOUT
from .policy import PolicyError, enforce_output_policy, sanitize_result
from .prompts import SYSTEM_PROMPT, build_user_prompt


class AnalyzerError(Exception):
    pass


def _extract_json(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise AnalyzerError("Empty response from analysis endpoint.")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError as e:
            raise AnalyzerError(f"Invalid JSON response: {e}") from e
    raise AnalyzerError("Response did not contain valid JSON.")


def _normalize_result(data: dict[str, Any]) -> dict[str, Any]:
    findings = data.get("findings") if isinstance(data.get("findings"), list) else []
    norm_findings = []
    for f in findings:
        if not isinstance(f, dict):
            continue
        norm_findings.append({
            "title": str(f.get("title", "Untitled finding")),
            "severity": str(f.get("severity", "Medium")),
            "location": str(f.get("location", "Unknown")),
            "evidence": str(f.get("evidence", "")),
            "impact": str(f.get("impact", "")),
            "reproduction": [str(x) for x in (f.get("reproduction") or [])],
            "remediation": [str(x) for x in (f.get("remediation") or [])],
        })
    recs = data.get("recommendations") if isinstance(data.get("recommendations"), list) else []
    return {
        "summary": str(data.get("summary", "No summary provided.")),
        "risk_level": str(data.get("risk_level", "Medium")),
        "findings": norm_findings,
        "recommendations": [str(x) for x in recs],
    }


def analyze_target(
    *,
    endpoint: str,
    api_key: str,
    model: str,
    target_type: str,
    target: str,
    content: str,
    ownership_note: str,
) -> dict[str, Any]:
    endpoint = (endpoint or DEFAULT_ENDPOINT).strip()
    model = (model or DEFAULT_MODEL).strip()
    api_key = (api_key or "").strip()
    if not endpoint:
        raise AnalyzerError("Analysis endpoint is required.")
    if not api_key:
        raise AnalyzerError("API key is required.")

    # Hard boundary: only support chat-completions compatible endpoint to keep behavior predictable.
    if "/chat/completions" not in endpoint:
        raise AnalyzerError("Endpoint must be a chat completions URL ending with /chat/completions.")

    payload = {
        "model": model,
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(target_type, target, content, ownership_note)},
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as e:
        raise AnalyzerError(f"Request failed: {e}") from e

    if resp.status_code >= 400:
        detail = resp.text[:400]
        raise AnalyzerError(f"Endpoint error {resp.status_code}: {detail}")

    try:
        body = resp.json()
    except ValueError as e:
        raise AnalyzerError("Endpoint returned a non-JSON response.") from e

    try:
        content_text = body["choices"][0]["message"]["content"]
    except Exception as e:
        raise AnalyzerError(f"Unexpected response format: {e}") from e

    if isinstance(content_text, list):
        content_text = "".join(part.get("text", "") if isinstance(part, dict) else str(part) for part in content_text)

    raw_text = str(content_text)
    try:
        enforce_output_policy(raw_text)
    except PolicyError as e:
        raise AnalyzerError(str(e)) from e

    data = _extract_json(raw_text)
    normalized = _normalize_result(data)
    safe = sanitize_result(normalized)

    # Re-check serialized safe output as defense-in-depth.
    enforce_output_policy(json.dumps(safe, ensure_ascii=False))
    return safe
