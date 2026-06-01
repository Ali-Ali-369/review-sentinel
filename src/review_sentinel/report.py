from __future__ import annotations

import json
from dataclasses import asdict

from .models import ReviewReport


def render_markdown(report: ReviewReport) -> str:
    total_added = sum(file.added for file in report.files)
    total_deleted = sum(file.deleted for file in report.files)
    lines = [
        "# Review Sentinel Report",
        "",
        "## Patch Summary",
        "",
        f"- Files changed: {len(report.files)}",
        f"- Lines added: {total_added}",
        f"- Lines deleted: {total_deleted}",
        f"- Test evidence: {report.test_summary}",
        "",
        "## Findings",
        "",
    ]

    if not report.findings:
        lines.append("- No review risks detected by the current rule set.")
    else:
        for finding in report.findings:
            lines.append(f"### {finding.severity.upper()} - {finding.title}")
            lines.append("")
            lines.append(f"- Detail: {finding.detail}")
            if finding.files:
                lines.append(f"- Files: {', '.join(finding.files)}")
            lines.append("")

    lines.extend(["", "## Changed Files", ""])
    for file in report.files:
        suffix = " binary" if file.binary else ""
        lines.append(f"- {file.path}: +{file.added}/-{file.deleted}{suffix}")

    return "\n".join(lines).rstrip() + "\n"


def render_json(report: ReviewReport) -> str:
    return json.dumps(asdict(report), indent=2, sort_keys=True) + "\n"
