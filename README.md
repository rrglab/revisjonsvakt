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

[RSAL 1.0](LICENSE), source-available.

## Licensing (prospective)
[RSAL 1.0](LICENSE): up to two commercial human users free; from the third a commercial license is required. AI agents do not count. Prior MIT grants remain valid. [Paid subscriptions](https://github.com/rrglab/rrglab/blob/main/COMMERCIAL-SUBSCRIPTION-POLICY.txt).
