"""Scanner — scan kode for governance-bypass.

Søkjer etter:
- `pragma: no cover` og variantar
- Filer utan manifest-referanse
- Uverifiserte påstandar (unverified claims)
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator


@dataclass
class Finding:
    """Eitt funn frå scanning."""

    file_path: str
    line_number: int
    line_content: str
    finding_type: str  # PRAGMA_NO_COVER | MISSING_MANIFEST | UNVERIFIED_CLAIM
    severity: str  # LOW | MEDIUM | HIGH | CRITICAL
    message: str = ""


@dataclass
class ScanResult:
    """Resultat av ein scan over ein kodebase."""

    target_path: str
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0
    files_skipped: int = 0

    @property
    def total_findings(self) -> int:
        return len(self.findings)

    @property
    def by_severity(self) -> dict[str, list[Finding]]:
        result: dict[str, list[Finding]] = {}
        for f in self.findings:
            result.setdefault(f.severity, []).append(f)
        return result


# Mønster for ulike funntypar
PRAGMA_NO_COVER_RE = re.compile(
    r"(?:#|//|--|%|<!--)\s*pragma\s*:\s*no\s*cover\b",
    re.IGNORECASE,
)

# Uverifiserte påstandar — ord som indikerer påstand utan prov
UNVERIFIED_CLAIM_RE = re.compile(
    r"(?i)\b(this\s+(is\s+)?(safe|secure|tested|proven|verified|guaranteed))\b"
    r"|\b(proven\s+(to\s+)?(work|be\s+(safe|secure|correct)))\b",
)

# Filer som bør sjekkast for manifest-referanse
SCANNABLE_EXTENSIONS = {".py", ".js", ".ts", ".go", ".rs", ".java", ".yaml", ".yml", ".json", ".toml", ".md", ".sh"}
SKIPPED_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    "dist", "build", ".egg-info", ".tox", ".mypy_cache",
    ".pytest_cache", ".ruff_cache",
}
MANIFEST_FILENAME = "repo-manifest.yaml"


class Scanner:
    """Scan kode for governance-bypass-mønster."""

    def __init__(self, target_path: str | Path):
        self.target = Path(target_path).resolve()
        self.result = ScanResult(target_path=str(self.target))

    def scan(self) -> ScanResult:
        """Køyr alle scan-sjekkar."""
        self.result = ScanResult(target_path=str(self.target))

        for file_path in self._iter_files():
            rel_path = file_path.relative_to(self.target)
            self._scan_file(file_path, str(rel_path))

        return self.result

    def _iter_files(self) -> Iterator[Path]:
        """Iterer over alle scannable filer i target."""
        for root, dirs, files in os.walk(self.target):
            # Fjern skippa mapper
            dirs[:] = [d for d in dirs if d not in SKIPPED_DIRS and not d.startswith(".")]

            for fname in files:
                fpath = Path(root) / fname
                ext = fpath.suffix.lower()
                if ext in SCANNABLE_EXTENSIONS:
                    self.result.files_scanned += 1
                    yield fpath
                else:
                    self.result.files_skipped += 1

    def _scan_file(self, fpath: Path, rel_path: str) -> None:
        """Scan ei fil for governance-bypass."""
        try:
            content = fpath.read_text(encoding="utf-8", errors="replace")
        except (OSError, UnicodeDecodeError):
            self.result.files_skipped += 1
            return

        lines = content.splitlines()
        for lineno, line in enumerate(lines, 1):
            # Sjekk pragma: no cover
            if PRAGMA_NO_COVER_RE.search(line):
                self.result.findings.append(
                    Finding(
                        file_path=rel_path,
                        line_number=lineno,
                        line_content=line.strip(),
                        finding_type="PRAGMA_NO_COVER",
                        severity="HIGH",
                        message="Testdekkingsbypass funnen — pragma: no cover",
                    )
                )

            # Sjekk uverifiserte påstandar (berre i .md og .py)
            if fpath.suffix in {".md", ".py"}:
                if UNVERIFIED_CLAIM_RE.search(line):
                    self.result.findings.append(
                        Finding(
                            file_path=rel_path,
                            line_number=lineno,
                            line_content=line.strip(),
                            finding_type="UNVERIFIED_CLAIM",
                            severity="MEDIUM",
                            message="Uverifisert påstand — manglar dokumentasjon",
                        )
                    )

        # Sjekk manglande manifest-referanse (for .py-filer)
        if fpath.suffix == ".py" and self.target != fpath.parent:
            # Sjekk om manifestet i rota refererer til denne fila
            manifest_path = self.target / MANIFEST_FILENAME
            if manifest_path.exists():
                manifest_content = manifest_path.read_text(encoding="utf-8", errors="replace")
                if rel_path not in manifest_content:
                    self.result.findings.append(
                        Finding(
                            file_path=rel_path,
                            line_number=0,
                            line_content="",
                            finding_type="MISSING_MANIFEST",
                            severity="LOW",
                            message=f"Fila er ikkje referert i {MANIFEST_FILENAME}",
                        )
                    )
