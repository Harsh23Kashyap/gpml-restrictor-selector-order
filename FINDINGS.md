# Findings

Paper: "Graph Pattern Matching in GQL and SQL/PGQ" (arXiv 2112.06217v1). All numbers come from our own Python evaluator (src/gpml/), not the authors' code; the authors released none.

## Primary result: inconclusive

Question: GPML applies the TRAIL restrictor during matching and the ALL SHORTEST selector afterwards (Section 5.1). How often does the opposite order give a different answer, and does it depend on density?

- Cohort: 49 sparse graphs (6 nodes, 9 edges) and 49 dense graphs (6 nodes, 15 edges), seeds 0 to 48, none dropped.
- Two-segment pattern `s ->* w ->* t`: 9 of 1,288 eligible tuples were discordant in sparse graphs and 28 of 4,088 in dense graphs.
- Mean per-graph discordance rate: sparse 0.0034, dense 0.0058.
- Primary endpoint, dense minus sparse: 0.0024, Welch 95% interval -0.0020 to 0.0067; bootstrap 95% interval (10,000 resamples) -0.0017 to 0.0068.
- The sealed target was a lower bound above 0. It was missed. The interval contains 0 and extends past the 0.005 equivalence margin, so under the sealed analysis plan the result is inconclusive: these 98 graphs neither show that density raises the rate nor show that it does not.

## Control beside it

- Single-segment pattern `s ->* t` on the same 98 graphs: 0 discordant tuples, as the theory predicts (a shortest walk between two nodes never repeats an edge). The mechanism check passed.
- The discordant-tuple floor (at least 10 in the dense condition) was met with 28.

## What failed

- The power estimate was optimistic. The development slice (seeds 1000 to 1009) gave a dense rate of 0.0148; the sealed cohort gave 0.0058. The size rule of 49 graphs per condition was computed from the development spread and difference, so the cohort was too small for the real effect size.

## Baseline on the paper's own examples

Our evaluator reproduced 8 of 9 reported items exactly on the Figure 1 graph.

- Section 5.2: the paper calls a 6-edge path "the only solution" for ALL SHORTEST `Scott ->+ (blocked) ->+ Charles` with the test inside the pattern. In our transcription of Figure 1 a 5-edge path exists, (a1,t1,a3,t2,a2,t3,a4,t4,a6,t6,a5), through transfer t6 from a6 to a5. The paper itself uses t6 as an a6 to a5 edge elsewhere. This is a difference in a worked example, not in the semantics the paper defines; we may have read the figure differently from the authors, and the t4 to t8 ids are our assignment by box position.
- Section 5.1 closing example: the query names owner 'Natalia', who is not in Figure 1. Read with Charles (owner of a5), it matches the printed result exactly. As printed it matches nothing.
- Section 6: under ACYCLIC our evaluator keeps 0 of 4 bindings, since each one starts and ends its transfer loop at a4. The paper says the n = 7 bindings would be dropped, which agrees; it does not state the n = 4 count.

## Checks on the run

- Separately implemented local validation: a validator that imports no producer module recomputed all 8 summary fields from the 98 progress rows and matched each exactly; it rejected 6 of 6 corruption tests.
- Clean rerun in a fresh directory: all 98 rows and all 8 summary fields matched exactly.

## Limits

- Directed chain patterns, TRAIL and ALL SHORTEST only, on 6-node uniform random multigraphs at two densities. Nothing here covers undirected edges, other restrictors or selectors, labelled or real graphs, or any vendor implementation of GQL or SQL/PGQ.
- The validator checks arithmetic and structure, not the evaluator's per-tuple answers. Evaluator correctness rests on the 8 of 9 baseline matches.

## Unrun

- An independent re-implementation of the per-graph discordance count from the Section 5.1 definitions.
- A larger cohort sized from the sealed rates (would need a new sealed protocol).
- A novelty search for prior measurements of the order effect.
