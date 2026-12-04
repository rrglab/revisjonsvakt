"""Reporter — generer rapport frå scan-resultat.

Lag menneskelesbare og maskinlesbare rapportar.
"""

from __future__ import annotations

import json
from typing import Any

from .scanner import ScanResult


class Reporter:
    """Generer rapportar frå ScanResult."""

    def __init__(self, result: ScanResult):
        self.result = result

    def summary_text(self) -> str:
        """Generer ein kort oppsummering."""
        by_type: dict[str, int] = {}
        by_sev: dict[str, int] = {}
        for f in self.result.findings:
            by_type[f.finding_type] = by_type.get(f.finding_type, 0) + 1
            by_sev[f.severity] = by_sev.get(f.severity, 0) + 1

        lines = [
            "=== Revisjonsvakt Scan Summary ===",
            f"Target: {self.result.target_path}",
            f"Files scanned: {self.result.files_scanned}",
            f"Files skipped: {self.result.files_skipped}",
            f"Total findings: {self.result.total_findings}",
            "",
        ]

        if by_sev:
            lines.append("By severity:")
            for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
                if sev in by_sev:
                    lines.append(f"  {sev}: {by_sev[sev]}")
            lines.append("")

        if by_type:
            lines.append("By type:")
            for t, c in sorted(by_type.items()):
                lines.append(f"  {t}: {c}")
            lines.append("")

        return "\n".join(lines)

    def detailed_text(self) -> str:
        """Generer detaljert rapport med alle funn."""
        lines = [
            "=== Revisjonsvakt Detailed Report ===",
            f"Target: {self.result.target_path}",
            "",
        ]

        if not self.result.findings:
            lines.append("No findings. Kodebasen er rein.")
            return "\n".join(lines)

        for idx, finding in enumerate(self.result.findings, 1):
            loc = f"L{finding.line_number}" if finding.line_number > 0 else "N/A"
            lines.append(f"[{idx:4d}] {finding.severity:8s} | {finding.finding_type}")
            lines.append(f"      File: {finding.file_path}:{loc}")
            lines.append(f"      {finding.message}")
            if finding.line_content:
                excerpt = finding.line_content[:80]
                lines.append(f"      Code: {excerpt}")
            lines.append("")

        return "\n".join(lines)

    def markdown_report(self) -> str:
        """Generer ein markdown-rapport."""
        lines = [
            f"# Revisjonsvakt Report — {self.result.target_path}",
            "",
            f"- **Files scanned:** {self.result.files_scanned}",
            f"- **Files skipped:** {self.result.files_skipped}",
            f"- **Total findings:** {self.result.total_findings}",
            "",
        ]

        if not self.result.findings:
            lines.append("_No findings — kodebasen er rein._")
            return "\n".join(lines)

        lines.append("## Findings\n")
        lines.append("| # | Severity | Type | File | Line | Message |")
        lines.append("|---|----------|------|------|------|---------|")

        for idx, f in enumerate(self.result.findings, 1):
            loc = str(f.line_number) if f.line_number > 0 else "N/A"
            lines.append(
                f"| {idx} | {f.severity} | {f.finding_type} "
                f"| `{f.file_path}` | {loc} | {f.message} |"
            )

        lines.append("")
        return "\n".join(lines)

    def json_report(self) -> dict[str, Any]:
        """Generer ein JSON-serialiserbar rapport."""
        return {
            "target": self.result.target_path,
            "files_scanned": self.result.files_scanned,
            "files_skipped": self.result.files_skipped,
            "total_findings": self.result.total_findings,
            "findings": [
                {
                    "file": f.file_path,
                    "line": f.line_number,
                    "type": f.finding_type,
                    "severity": f.severity,
                    "message": f.message,
                    "code": f.line_content[:120] if f.line_content else "",
                }
                for f in self.result.findings
            ],
        }
