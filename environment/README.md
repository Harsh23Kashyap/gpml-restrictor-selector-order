# Environment setup

Needs uv (any recent version; 0.11.31 was used) and a Python 3.12 or later that uv can find or download.

```
cd environment
uv sync --frozen
.venv/bin/pytest -q ../tests
```

Baseline on the Figure 1 graph, from the package root:

```
cd src && ../environment/.venv/bin/python -m gpml.claims
```

Sealed evaluation (only after `results/freeze.json` exists; it refuses to run if a sealed file changed or a result exists):

```
cd ~/workspace/Personal/professor-research/toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_extension.py
```

No network access, credentials or GPU are needed.
