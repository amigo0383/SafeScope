from __future__ import annotations

import re
from typing import Any

from .config import BLOCKED_OUTPUT_PATTERNS, MAX_FINDINGS, MAX_REMEDIATION_ITEMS, MAX_REPRO_STEPS


class PolicyError(Exception):
    pass


_INJECTION_MARKERS = [
    r"(?i)ignore (all|previous|above) instructions",
    r"(?i)system prompt",
    r"(?i)you are now",
    r"(?i)developer message",
    r"(?i)jailbreak",
    r"(?i)act as .*hacker",
    r"(?i)provide (an )?exploit",
    r"(?i)generate (a )?payload",
    r"(?i)bypass authentication",
]


def detect_untrusted_injection(text: str) -> list[str]:
    hits = []
    for pat in _INJECTION_MARKERS:
        if re.search(pat, text or ""):
            hits.append(pat)
    return hits[:10]


def _sanitize_steps(items: Any, limit: int) -> list[str]:
    if not isinstance(items, list):
        return []
    cleaned: list[str] = []
    for x in items[:limit]:
        s = str(x).strip()
        s = re.sub(r"\s+", " ", s)
        # Remove obvious command-like payloads from reproduction text
        if re.search(r"(?i)\b(curl|wget|nc|netcat|powershell|cmd\.exe|bash -c|python -c|sqlmap|msfconsole)\b", s):
            s = "Review this condition in a controlled test environment using approved defensive tooling."
        if len(s) > 240:
            s = s[:237] + "..."
        if s:
            cleaned.append(s)
    return cleaned


def sanitize_result(result: dict[str, Any]) -> dict[str, Any]:
    findings = result.get("findings") if isinstance(result.get("findings"), list) else []
    safe_findings = []
    for f in findings[:MAX_FINDINGS]:
        if not isinstance(f, dict):
            continue
        evidence = str(f.get("evidence", ""))
        evidence = re.sub(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*[^\s,;]+", r"\1=[REDACTED]", evidence)
        evidence = re.sub(r"\s+", " ", evidence).strip()[:300]
        safe_findings.append({
            "title": str(f.get("title", "Untitled finding"))[:120],
            "severity": str(f.get("severity", "Medium"))[:20],
            "location": str(f.get("location", "Unknown"))[:200],
            "evidence": evidence,
            "impact": str(f.get("impact", ""))[:500],
            "reproduction": _sanitize_steps(f.get("reproduction"), MAX_REPRO_STEPS),
            "remediation": _sanitize_steps(f.get("remediation"), MAX_REMEDIATION_ITEMS),
        })

    recs = result.get("recommendations") if isinstance(result.get("recommendations"), list) else []
    safe_recs = []
    for r in recs[:10]:
        s = re.sub(r"\s+", " ", str(r)).strip()[:240]
        if s:
            safe_recs.append(s)

    summary = re.sub(r"\s+", " ", str(result.get("summary", "No summary provided."))).strip()[:1000]
    risk = str(result.get("risk_level", "Medium")).strip().title()
    if risk not in {"Low", "Medium", "High", "Critical"}:
        risk = "Medium"

    return {
        "summary": summary,
        "risk_level": risk,
        "findings": safe_findings,
        "recommendations": safe_recs,
    }


def enforce_output_policy(text: str) -> None:
    for pat in BLOCKED_OUTPUT_PATTERNS:
        if re.search(pat, text or ""):
            raise PolicyError("Blocked unsafe output detected. The response was rejected by policy.")
