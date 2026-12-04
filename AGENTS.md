# Agent entry point — revisjonsvakt

`src/` contains the local source scanner; `examples/sample` is the intended authorized sample tree. Read [README.md](README.md) for project scope.

## Verify locally

Use Python 3.11+ from a clean checkout. Run only the fixture commands below; report the exact revision, results and any skips.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
rv scan examples/sample --format json
```

## Boundaries

Treat alerts as heuristic findings, not proof of a defect or bypass. Scan only authorized local sources and redact reports that may contain source text before sharing.
