from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from .config import APP_NAME, APP_VERSION, REPORTS_DIR


def _slug(text: str) -> str:
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif ch in {"-", "_", " "}:
            out.append("-")
    slug = "".join(out).strip("-")
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug[:60] or "target"


def build_report_markdown(
    *,
    target_type: str,
    target: str,
    ownership_note: str,
    result: dict[str, Any],
) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: list[str] = []
    lines.append(f"# {APP_NAME} Security Report")
    lines.append("")
    lines.append(f"- **Generated:** {now}")
    lines.append(f"- **Tool version:** {APP_VERSION}")
    lines.append(f"- **Target type:** {target_type}")
    lines.append(f"- **Target:** {target}")
    lines.append(f"- **Ownership attestation:** {ownership_note}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Overall risk:** {result.get('risk_level', 'Unknown')}")
    lines.append(f"- **Assessment:** {result.get('summary', '')}")
    lines.append("")

    findings = result.get("findings", [])
    lines.append(f"## Findings ({len(findings)})")
    lines.append("")
    if not findings:
        lines.append("No clear security issues were identified from the provided content. This does not guarantee absence of vulnerabilities.")
        lines.append("")
    else:
        for i, f in enumerate(findings, 1):
            lines.append(f"### {i}. {f.get('title', 'Untitled finding')}")
            lines.append("")
            lines.append(f"- **Severity:** {f.get('severity', 'Medium')}")
            lines.append(f"- **Location:** {f.get('location', 'Unknown')}")
            evidence = str(f.get("evidence", "")).strip()
            impact = str(f.get("impact", "")).strip()
            if evidence:
                lines.append(f"- **Evidence:** {evidence}")
            if impact:
                lines.append(f"- **Impact:** {impact}")
            lines.append("")
            repro = f.get("reproduction") or []
            lines.append("**Defensive verification:**")
            if repro:
                for step in repro:
                    lines.append(f"1. {step}")
            else:
                lines.append("1. Review the indicated location in a controlled environment and validate the condition manually.")
            lines.append("")
            rem = f.get("remediation") or []
            lines.append("**Remediation:**")
            if rem:
                for r in rem:
                    lines.append(f"- {r}")
            else:
                lines.append("- Apply a secure fix appropriate to this finding.")
            lines.append("")

    recs = result.get("recommendations") or []
    lines.append("## General Recommendations")
    lines.append("")
    if recs:
        for r in recs:
            lines.append(f"- {r}")
    else:
        lines.append("- Perform manual security review and testing in addition to automated analysis.")
        lines.append("- Add automated SAST/DAST/dependency scanning to CI.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("*Disclaimer: This report is automated guidance and may contain false positives or omissions. Use it for defensive review, not certification.*")
    lines.append("")
    return "\n".join(lines)


def save_report(markdown: str, target: str) -> Path:
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"safescope-report-{ts}-{_slug(target)}.md"
    path = REPORTS_DIR / name
    path.write_text(markdown, encoding="utf-8")
    return path
