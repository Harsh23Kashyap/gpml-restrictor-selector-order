# Restrictor and selector order in GPML

[Study website](https://harsh23kashyap.github.io/gpml-restrictor-selector-order/)

A small study of "Graph Pattern Matching in GQL and SQL/PGQ" (Deutsch et al., arXiv 2112.06217v1, CC BY 4.0). The authors released no code, so everything here runs on our own Python evaluator of the pattern semantics the paper defines.

## Question

GPML applies the TRAIL restrictor during matching and the ALL SHORTEST selector afterwards (Section 5.1). How often does the opposite order (shortest first, then drop walks that repeat an edge) give a different answer, and does the rate depend on graph density?

## Finding

- Inconclusive. On 49 sparse graphs (6 nodes, 9 edges) and 49 dense graphs (6 nodes, 15 edges), the order changed the answer for 9 of 1,288 eligible two-segment tuples (sparse) and 28 of 4,088 (dense).
- Mean per-graph rate: sparse 0.0034, dense 0.0058. Dense minus sparse 0.0024, Welch 95% interval -0.0020 to 0.0067, bootstrap 95% interval -0.0017 to 0.0068. The sealed target (lower bound above 0) was missed, and the interval extends past the 0.005 equivalence margin.
- Control: the single-segment pattern gave 0 discordant tuples on the same 98 graphs, as the semantics predicts.
- What failed: the cohort size came from a development slice whose dense rate (0.0148) was about 2.5 times the sealed one (0.0058), so the run was underpowered.

## What was reproduced, extended and built

- Reproduced: 8 of 9 reported items from the paper's Figure 1 examples matched exactly. The ninth (Section 5.2) differs: in our transcription of Figure 1 a 5-edge solution exists where the paper prints a 6-edge path as the only one. This may be a difference in reading the figure (transfer ids t4 to t8 are our assignment by box position).
- Extended and measured: the order experiment above, under a protocol sealed before the run (`PROTOCOL.md`, `results/freeze.json`).
- Application: a static site (`website/`) with a graph bench that steps through each of the 98 graphs, compares two of them and exports the selection as JSON, plus a per-graph rate chart.

## Run it

Needs uv and Python 3.12 or later. From this folder:

```
(cd environment && uv sync --frozen && .venv/bin/pytest -q -p no:cacheprovider ../tests)
(cd src && ../environment/.venv/bin/python -B -m gpml.claims)
D="$(mktemp -d)" && cp -R results/extension "$D/" && python3 -B validate/validate_extension.py "$D/extension"
python3 -B website/tools/check_export.py qa/exports/study-098-dense-41-vs-sparse-41.json
```

The sealed run (about 10 minutes on one CPU) is `environment/.venv/bin/python scripts/run_extension.py`; it refuses to run if a sealed file changed or a result already exists. The clean rerun is `scripts/rerun_clean.py`.

Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels

- C1 to C5: actual local execution (C1 also clean rerun).
- C6: separately implemented local validation.
- Site: locally QA checked (42 of 42 checks). Hosting: awaiting deployment.

## Limits

- Directed chain patterns, TRAIL and ALL SHORTEST only, on 6-node uniform random multigraphs at two densities. Nothing here covers undirected edges, other restrictors or selectors, labelled or real graphs, or any vendor implementation of GQL or SQL/PGQ.
- The validator checks arithmetic and structure, not the evaluator's per-tuple answers; evaluator correctness rests on the 8 of 9 baseline matches.
- No novelty search was run for prior measurements of this order effect.

## Licenses and credits

Our code is MIT (`LICENSE`). The paper is CC BY 4.0; its Figure 1 ids and printed paths are quoted with attribution. See `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Written with AI assistance. This project is not affiliated with or endorsed by the paper's authors or their institutions.
