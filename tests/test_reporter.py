"""Testar for reporter."""
import tempfile
from pathlib import Path

import pytest

from revisjonsvakt.reporter import Reporter
from revisjonsvakt.scanner import Finding, ScanResult


class TestReporter:
    def test_empty_report(self):
        result = ScanResult(target_path="/test")
        reporter = Reporter(result)
        summary = reporter.summary_text()
        assert "Total findings: 0" in summary
        assert "No findings" in reporter.detailed_text()

    def test_summary_with_findings(self):
        result = ScanResult(target_path="/test")
        result.findings.append(
            Finding(
                file_path="test.py",
                line_number=5,
                line_content="pragma: no cover",
                finding_type="PRAGMA_NO_COVER",
                severity="HIGH",
                message="Test",
            )
        )
        reporter = Reporter(result)
        summary = reporter.summary_text()
        assert "PRAGMA_NO_COVER: 1" in summary
        assert "HIGH: 1" in summary

    def test_detailed_text(self):
        result = ScanResult(target_path="/test")
        result.findings.append(
            Finding(
                file_path="test.py",
                line_number=3,
                line_content="some code here",
                finding_type="PRAGMA_NO_COVER",
                severity="HIGH",
                message="Found bypass",
            )
        )
        reporter = Reporter(result)
        text = reporter.detailed_text()
        assert "HIGH" in text
        assert "test.py" in text
        assert "some code here" in text

    def test_markdown_report(self):
        result = ScanResult(target_path="/test")
        result.findings.append(
            Finding(
                file_path="bad.py",
                line_number=1,
                line_content="",
                finding_type="PRAGMA_NO_COVER",
                severity="HIGH",
                message="Detected",
            )
        )
        reporter = Reporter(result)
        md = reporter.markdown_report()
        assert "| 1 | HIGH" in md
        assert "bad.py" in md

    def test_markdown_empty(self):
        result = ScanResult(target_path="/test")
        reporter = Reporter(result)
        md = reporter.markdown_report()
        assert "No findings" in md

    def test_json_report(self):
        result = ScanResult(target_path="/test")
        result.findings.append(
            Finding(
                file_path="test.py",
                line_number=5,
                line_content="code",
                finding_type="PRAGMA_NO_COVER",
                severity="HIGH",
                message="Test",
            )
        )
        reporter = Reporter(result)
        js = reporter.json_report()
        assert js["total_findings"] == 1
        assert js["findings"][0]["file"] == "test.py"
        assert js["findings"][0]["type"] == "PRAGMA_NO_COVER"

    def test_json_empty(self):
        result = ScanResult(target_path="/test")
        reporter = Reporter(result)
        js = reporter.json_report()
        assert js["total_findings"] == 0
        assert js["findings"] == []
