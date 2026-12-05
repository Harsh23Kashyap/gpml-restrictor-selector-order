# src

`gpml/` is our evaluator of the GPML pattern semantics from Sections 5 and 6 of arXiv 2112.06217.

- `figure1.py`: the Figure 1 graph, transcribed from the paper's TikZ source.
- `claims.py`: the baseline items from the paper's examples. Run `cd src && ../environment/.venv/bin/python -B -m gpml.claims`.
- `extension.py`: random graphs and the restrictor and selector order comparison.

These files are sealed in `results/freeze.json`; do not edit them.
