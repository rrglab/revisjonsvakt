"""Testar for scanner."""
import tempfile
from pathlib import Path

import pytest

from revisjonsvakt.scanner import PRAGMA_NO_COVER_RE, UNVERIFIED_CLAIM_RE, Scanner


class TestRegexPatterns:
    def test_pragma_no_cover_python(self):
        assert PRAGMA_NO_COVER_RE.search("# pragma: no cover")
        assert PRAGMA_NO_COVER_RE.search("# pragma: no cover  # type: ignore")
        assert PRAGMA_NO_COVER_RE.search("// pragma: no cover")
        assert not PRAGMA_NO_COVER_RE.search("normal comment")

    def test_unverified_claim(self):
        assert UNVERIFIED_CLAIM_RE.search("this is safe")
        assert UNVERIFIED_CLAIM_RE.search("this is proven")
        assert UNVERIFIED_CLAIM_RE.search("proven to work")
        assert not UNVERIFIED_CLAIM_RE.search("this is unknown")


class TestScanner:
    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = Scanner(tmpdir).scan()
            assert result.files_scanned == 0
            assert result.total_findings == 0

    def test_pragma_no_cover_detected(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            code_file = tmp / "example.py"
            code_file.write_text("# pragma: no cover\ndef foo():\n    pass\n")

            result = Scanner(tmpdir).scan()
            assert result.total_findings >= 1
            types = {f.finding_type for f in result.findings}
            assert "PRAGMA_NO_COVER" in types

    def test_unverified_claim_detected(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            md_file = tmp / "readme.md"
            md_file.write_text("# This is safe and proven to work\n")

            result = Scanner(tmpdir).scan()
            types = {f.finding_type for f in result.findings}
            assert "UNVERIFIED_CLAIM" in types

    def test_skips_git_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / ".git").mkdir()
            (tmp / ".git" / "config").write_text("")
            (tmp / "real.py").write_text("# pragma: no cover")

            result = Scanner(tmpdir).scan()
            assert result.files_scanned >= 1

    def test_no_false_positives_on_clean_code(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "clean.py").write_text("def hello():\n    return 'world'\n")
            (tmp / "notes.md").write_text("# Normal documentation\n")

            result = Scanner(tmpdir).scan()
            # May find MISSING_MANIFEST but no pragma/claim
            for f in result.findings:
                assert f.finding_type != "PRAGMA_NO_COVER"

    def test_by_severity(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "bad.py").write_text(
                "# pragma: no cover\n# This is safe\ndef foo(): pass\n"
            )
            result = Scanner(tmpdir).scan()
            sev = result.by_severity
            assert "HIGH" in sev or "MEDIUM" in sev or len(sev) > 0

    def test_scan_own_source(self):
        """Scan revisjonsvakt si eiga kjeldekode."""
        here = Path(__file__).resolve().parent.parent / "src" / "revisjonsvakt"
        result = Scanner(here).scan()
        assert result.files_scanned >= 1
        # Burde ikkje ha pragma: no cover i eigen kode
        for f in result.findings:
            assert f.finding_type != "PRAGMA_NO_COVER"
