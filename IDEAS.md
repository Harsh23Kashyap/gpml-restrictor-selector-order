# Ideas

## Candidates

1. Order sensitivity of restrictors and selectors: on random directed multigraphs, measure how often "TRAIL then ALL SHORTEST" differs from "ALL SHORTEST then keep trails" for waypoint patterns `s ->* w ->* t`, by density. Chosen.
2. Prefilter versus postfilter loss (Section 5.2): measure how often moving a node predicate from the pattern into the final WHERE empties the ALL SHORTEST answer, as a function of the share of nodes that satisfy it.
3. Deduplication effect of union versus multiset alternation (Section 6): count how many bindings union removes on graphs where node labels overlap (like c2, labelled City and Country).
4. ACYCLIC versus TRAIL answer counts on the same patterns, by graph cycle density.
5. Size of the TRAIL search space against the ALL SHORTEST walk search space (bindings enumerated per query), to show the cost of the order rule.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (Deutsch et al., arXiv 2112.06217, https://arxiv.org/abs/2112.06217), which gives the one Dave, Aretha, Mike example and no rate. Candidate 1 may already be measured in later formal semantics work on GPML; we did not check.

## Chosen hypothesis

Mechanism: the two orders can differ only when every shortest walk through the waypoint repeats an edge and some longer trail exists. A single-segment pattern can never differ, because a shortest walk between two nodes repeats no node. Extra edges create more alternative trails, so a denser graph should turn more "no shortest walk is a trail" cases into eligible, discordant ones.

Hypothesis: on random directed multigraphs with 6 nodes, the per-graph share of eligible `s ->* w ->* t` tuples whose answer changes when the selector runs before the restrictor is higher with 15 edges (dense) than with 9 edges (sparse); and it is exactly 0 for `s ->* t` in both.

Outcomes that can be told apart: dense above sparse (95% interval of the difference above 0), a tie (interval inside plus or minus 0.005), sparse above dense (interval below 0), or inconclusive (none of these). Any nonzero single-segment discordance falsifies the mechanism or exposes an evaluator bug. The direction was seen on the development slice (dense 0.0148, sparse 0.0031, 10 graphs each) before the hypothesis was fixed; the evaluation seeds are disjoint.
