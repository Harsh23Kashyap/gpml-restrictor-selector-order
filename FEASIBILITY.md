# Feasibility

Checked 2026-12-01 on this laptop (macOS, Apple silicon).

## Tools

- uv 0.11.31 (Homebrew). Environment Python: CPython 3.13.14 picked by uv for `requires-python >=3.12`.
- One pinned dependency: pytest 8.4.2 (resolved to 7 packages in environment/uv.lock). The evaluator itself uses only the standard library.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Inputs

- Paper PDF, arXiv 2112.06217v1, sha256 7858f7f6ed28f63f872f3b9b0aa59921553b2d99d9048269ac3b3cefab8055f2.
- Source bundle, sha256 f25c09ff298ca7aac7bb08a5fd31030d60a336afcb2cd2835424a668dad5c999 (both in the shared cache under papers/arxiv-2112.06217/). The Figure 1 graph is transcribed by hand into src/gpml/figure1.py from pg.tex.
- Random graphs are generated from integer seeds with Python's `random.Random`; no downloaded data.

## Preflight

- `environment/.venv/bin/pytest -q tests`: 10 passed in 0.19 s.
- Baseline (all Figure 1 examples): 0.10 s.
- Development slice, 10 graphs per condition: sparse 1.09 s, dense 143.42 s (about 14 s per dense graph). The sealed run uses 49 graphs per condition, estimated (unrun) at about 12 minutes dense plus 6 s sparse.
