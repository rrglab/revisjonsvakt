"""CLI for Revisjonsvakt.

Kommandolinjegrensesnitt for å scanne kode og generere rapportar.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .scanner import Scanner
from .reporter import Reporter


def cmd_scan(args: argparse.Namespace) -> None:
    """Scan ei mappe og vis resultat."""
    target = Path(args.target).resolve()
    if not target.is_dir():
        print(f"Error: {target} is not a directory", file=sys.stderr)
        sys.exit(1)

    scanner = Scanner(target)
    result = scanner.scan()
    reporter = Reporter(result)

    if args.format == "json":
        print(json.dumps(reporter.json_report(), indent=2, ensure_ascii=False))
    elif args.format == "markdown":
        print(reporter.markdown_report())
    else:
        print(reporter.summary_text())
        if result.findings:
            print()
            print(reporter.detailed_text())

    if result.findings and args.fail_on_findings:
        sys.exit(1)


def cmd_report(args: argparse.Namespace) -> None:
    """Scan og generer rapport (alias for scan med markdown-format)."""
    args.format = "markdown"
    args.fail_on_findings = False
    cmd_scan(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rv",
        description="Revisjonsvakt — governance-bypass scanner",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # scan
    scan = sub.add_parser("scan", help="Scan ei mappe for governance-bypass")
    scan.add_argument("target", help="Mappe å scanne")
    scan.add_argument("--format", "-f", choices=["text", "json", "markdown"], default="text")
    scan.add_argument("--fail-on-findings", action="store_true", help="Exit med kode 1 om funn finst")
    scan.set_defaults(func=cmd_scan)

    # report
    report = sub.add_parser("report", help="Generer rapport frå scan")
    report.add_argument("target", help="Mappe å scanne")
    report.set_defaults(func=cmd_report)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
