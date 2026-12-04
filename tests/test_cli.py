"""Testar for CLI."""
import pytest

from revisjonsvakt.cli import build_parser


class TestCLI:
    def test_build_parser(self):
        parser = build_parser()
        assert parser.prog == "rv"

    def test_scan_parsing(self):
        parser = build_parser()
        args = parser.parse_args(["scan", "/some/path"])
        assert args.command == "scan"
        assert args.target == "/some/path"

    def test_scan_with_format(self):
        parser = build_parser()
        args = parser.parse_args(["scan", "/path", "--format", "json"])
        assert args.format == "json"

    def test_scan_with_fail(self):
        parser = build_parser()
        args = parser.parse_args(["scan", "/path", "--fail-on-findings"])
        assert args.fail_on_findings is True

    def test_report_parsing(self):
        parser = build_parser()
        args = parser.parse_args(["report", "/some/path"])
        assert args.command == "report"
        assert args.target == "/some/path"
