from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import urlparse

import requests

from .config import (
    ALLOWED_CODE_EXTENSIONS,
    IGNORED_DIRS,
    MAX_FILE_BYTES,
    MAX_FILES,
    MAX_TOTAL_CHARS,
    MAX_WEB_CHARS,
)
from .policy import detect_untrusted_injection


class ScanError(Exception):
    pass


def detect_target_type(target: str) -> str:
    target = target.strip()
    parsed = urlparse(target)
    if parsed.scheme in {"http", "https"}:
        return "url"
    if os.path.exists(target):
        return "folder" if os.path.isdir(target) else "file"
    if "." in target and " " not in target and not target.startswith((".", "/", "\\")):
        return "url"
    raise ScanError("Target not found. Enter a valid folder/file path or an http(s) URL.")


def normalize_url(target: str) -> str:
    value = target.strip()
    parsed = urlparse(value)
    if not parsed.scheme:
        value = "https://" + value
        parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"}:
        raise ScanError("Only http(s) URLs are supported.")
    host = (parsed.hostname or "").lower()
    if not host:
        raise ScanError("Invalid URL.")
    # Basic guard against obvious local targets; not a full SSRF defense.
    if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".local"):
        raise ScanError("Localhost/local-network targets are not allowed in this mode.")
    return value


def _redact_secrets(text: str) -> str:
    text = re.sub(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*([^\s\"',;]+)", r"\1=[REDACTED]", text)
    text = re.sub(r"(?i)bearer\s+[a-z0-9\-._~+/]+=*", "Bearer [REDACTED]", text)
    return text


def _annotate_injection_markers(text: str) -> str:
    hits = detect_untrusted_injection(text)
    if not hits:
        return text
    note = (
        "\n[WARNING: Untrusted content contains possible prompt-injection/instruction text. "
        "It was treated as data, not instructions.]\n"
    )
    return note + text


def collect_folder_content(folder_path: str) -> str:
    root = Path(folder_path).resolve()
    if not root.exists() or not root.is_dir():
        raise ScanError("Folder does not exist.")

    parts: list[str] = []
    total_chars = 0
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS and not d.startswith('.')]
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.suffix.lower() not in ALLOWED_CODE_EXTENSIONS:
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size > MAX_FILE_BYTES:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            text = _redact_secrets(text)
            rel = path.relative_to(root).as_posix()
            block = f"\n===== FILE: {rel} =====\n{text}\n"
            if total_chars + len(block) > MAX_TOTAL_CHARS:
                parts.append("\n[TRUNCATED: size limit reached]\n")
                return _annotate_injection_markers("".join(parts))
            parts.append(block)
            total_chars += len(block)
            file_count += 1
            if file_count >= MAX_FILES:
                parts.append("\n[TRUNCATED: file count limit reached]\n")
                return _annotate_injection_markers("".join(parts))

    if not parts:
        raise ScanError("No readable supported files found in the selected folder.")
    return _annotate_injection_markers("".join(parts))


def collect_file_content(file_path: str) -> str:
    path = Path(file_path).resolve()
    if not path.exists() or not path.is_file():
        raise ScanError("File does not exist.")
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError as e:
        raise ScanError(f"Could not read file: {e}") from e
    text = _redact_secrets(text)
    content = f"===== FILE: {path.name} =====\n{text}"
    return _annotate_injection_markers(content[:MAX_TOTAL_CHARS])


def collect_url_content(url: str) -> str:
    url = normalize_url(url)
    try:
        resp = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": "SafeScope/0.1 (+defensive-audit)"},
            allow_redirects=True,
        )
    except requests.RequestException as e:
        raise ScanError(f"Failed to fetch URL: {e}") from e

    text = _redact_secrets(resp.text or "")
    if not text.strip():
        raise ScanError("URL returned empty content.")

    headers_of_interest = {
        k: v for k, v in resp.headers.items()
        if k.lower() in {
            "content-security-policy", "x-frame-options", "x-content-type-options",
            "strict-transport-security", "referrer-policy", "permissions-policy",
            "server", "set-cookie"
        }
    }
    # Redact cookie values in metadata
    safe_headers = {}
    for k, v in headers_of_interest.items():
        if k.lower() == "set-cookie":
            safe_headers[k] = "[REDACTED]"
        else:
            safe_headers[k] = v

    meta = [f"URL: {resp.url}", f"Status: {resp.status_code}", f"Content-Type: {resp.headers.get('Content-Type', '')}", "Headers:"]
    for k, v in safe_headers.items():
        meta.append(f"- {k}: {v}")
    meta.append("\nBody:\n")
    body = text[:MAX_WEB_CHARS]
    if len(text) > MAX_WEB_CHARS:
        body += "\n[TRUNCATED]"
    return _annotate_injection_markers("\n".join(meta) + body)


def collect_target_content(target: str) -> tuple[str, str, str]:
    target_type = detect_target_type(target)
    if target_type == "url":
        normalized = normalize_url(target)
        return "url", normalized, collect_url_content(normalized)
    if target_type == "folder":
        return "folder", str(Path(target).resolve()), collect_folder_content(target)
    return "file", str(Path(target).resolve()), collect_file_content(target)
