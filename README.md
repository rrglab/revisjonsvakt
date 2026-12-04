# Revisjonsvakt

Local source-code scanner for test-coverage exclusions, missing manifest references and unsupported-claim markers. Findings are heuristic indicators, not proof of a bypass or defect.

## Quick start

```sh
git clone https://github.com/rrglab/revisjonsvakt.git
cd revisjonsvakt
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
rv scan examples/sample --format json
```

Python 3.11+. No runtime dependencies or network calls. Scan only authorized directories. Reports can contain source lines; redact before sharing. See `rv --help` for other options. **AI agent?** Read [AGENTS.md](AGENTS.md).

MIT.
