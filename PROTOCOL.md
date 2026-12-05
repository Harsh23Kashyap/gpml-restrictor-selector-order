# Protocol: how often does running the selector before the restrictor change a GPML answer?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Nothing in this file has been run on the evaluation seeds. The development slice (seeds 1000 to 1009) was run before the seal and is listed in results/exposure-ledger.md.

## Question

GPML applies restrictors during matching and selectors after deduplication (arXiv 2112.06217, Section 5.1). On random graphs, how often does the opposite order give a different answer for ALL SHORTEST with TRAIL, and does that depend on density?

## Hypothesis

For `s ->* w ->* t` on 6-node random directed multigraphs, the mean per-graph discordance rate is higher with 15 edges than with 9 edges. For `s ->* t` it is exactly 0 in both conditions (mechanism check: a shortest walk between two nodes never repeats an edge, so the swap can only matter when a waypoint forces a detour).

## Data

Random directed multigraphs from `gpml.extension.random_graph(n_nodes, n_edges, seed)`: each edge picks an ordered pair of distinct nodes uniformly with Python's `random.Random(seed)`. Self-loops are excluded, parallel edges are allowed. No external data.

## Evaluation cohort

- Sparse: 6 nodes, 9 edges, seeds 0 to 48 (49 graphs). Dense: 6 nodes, 15 edges, seeds 0 to 48 (49 graphs).
- Within each graph, every ordered triple of distinct nodes (120) for the two-segment pattern and every ordered pair (30) for the single-segment pattern. A tuple is eligible when the GPML order returns at least one binding.
- Development slice, used before the seal: seeds 1000 to 1009 per condition. It is not reused.
- Size rule: the smallest number of graphs per condition whose 95% interval half-width for the difference of means is at most 0.005, using the development standard deviations (0.0099 sparse, 0.0147 dense): ceil((1.96 x 0.0177 / 0.005)^2) = 49.

## Methods

Our own evaluator (src/gpml/__init__.py). For each eligible tuple, compute R = ALL SHORTEST over deduplicated TRAIL bindings (GPML order) and S = the trails among ALL SHORTEST over deduplicated walks (swapped order; walks enumerated up to k(|V| minus 1) plus the segment minimums, which no shortest walk exceeds). The tuple is discordant when R and S differ as sets of (path, waypoint positions).

## Control

Within-graph control: the single-segment pattern on the same graphs, where the theory predicts 0 discordance. Between conditions, sparse graphs serve as the comparison for dense ones. The evaluator's correctness was checked against the paper's worked examples (8 of 9 items exact, BASELINE_FIDELITY.md).

## Primary endpoint

Difference in mean per-graph two-segment discordance rate, dense minus sparse, with its 95% interval. Numerical target for "dense higher": the lower interval bound above 0.

## Analysis plan

- Independent unit: the graph. Tuples within a graph are clustered, so the rate is computed per graph and graphs are averaged; graphs with no eligible two-segment tuple are dropped and counted.
- Discriminating-power check (development slice, before the seal): the comparison reproduces the paper's ordering on Figure 1 (GPML order 2 bindings, swapped order 0, for Dave, Aretha, Mike), and the single-segment control gave 0 discordant tuples in all 20 development graphs. A first draft targeted a 0.03 half-width (2 graphs per condition), which cannot resolve a 0.0117 difference; the target was tightened to 0.005 before the seal.
- Minimum detectable effect: 0.005 half-width at 49 graphs per condition (from the development slice); the development difference was 0.0117.
- Method: Welch normal interval (difference of means, unpooled variances) as primary; percentile bootstrap over graphs, 10,000 resamples, seed 7, as a check.
- Discordant-tuple floor: at least 10 discordant tuples in the dense condition; below that the result is inconclusive whatever the interval says.
- Equivalence margin for a tie: the whole interval inside plus or minus 0.005.
- Inconclusive: the interval contains 0 and leaves the margin, or the floor is not met, or the two interval methods disagree on the sign of the lower bound.

## Secondary measures

Mean rates per condition, eligible and discordant tuple totals, single-segment discordance totals, run time.

## Costs

CPU only. About 14 s per dense graph and 0.1 s per sparse graph on the development slice, so about 12 minutes for the sealed run (estimate, unrun). Run under `prt heavy`.

## Rerun tolerance

The run is deterministic (fixed seeds, sorted iteration). A clean rerun must reproduce every count and the primary difference exactly; the bootstrap interval must match exactly because its seed is fixed.

## Failure handling

The runner exits before any work if `check_seal` reports a change, and `open_new` refuses to overwrite results/extension/. A crash or timeout keeps its partial progress.jsonl and log; a fix goes in AMENDMENT-1.md with a new run directory. Any nonzero single-segment discordance stops interpretation of the primary endpoint and is reported as a mechanism or evaluator failure.

## Validation scope

Covers only directed chain patterns, TRAIL and ALL SHORTEST, on 6-node uniform random multigraphs at two densities. It says nothing about undirected edges, other restrictors or selectors, labelled or weighted real graphs, or any vendor implementation of GQL or SQL/PGQ.

## Unrun

- The sealed evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- A clean rerun of the same command in a fresh results directory.
- Novelty search for prior measurements of the order effect (quick depth skipped it).
