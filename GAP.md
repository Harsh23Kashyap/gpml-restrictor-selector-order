# Gap

## Demonstrated

The paper (arXiv 2112.06217v1, SIGMOD 2022) defines GPML, the pattern matching core shared by SQL/PGQ and GQL, and illustrates its semantics with worked examples on one 14-node property graph (Figure 1). It has no experiments. Its central design rule for path modes is that restrictors (TRAIL, ACYCLIC, SIMPLE) act during matching and selectors (ANY SHORTEST, ALL SHORTEST and others) act after deduplication (Section 5.1). The only evidence that the order matters is one example: ALL SHORTEST TRAIL from Dave through Aretha to Mike returns 2 bindings of 7 edges, while the one 5-edge walk is not a trail.

## Reproducible here

Every worked example in Sections 5.1, 5.2 and 6 is an exact count on a graph given in the paper source, so our own evaluator can check them in under a second. Our baseline matched 8 of 9 items exactly (BASELINE_FIDELITY.md); the ninth is an inconsistency in the paper's Section 5.2 example.

## Weakness

- The restrictor-before-selector rule is argued with one hand-picked example. The paper does not say how often the two orders give different answers on other graphs, or for which pattern shapes they can differ at all.
- Two examples do not fit Figure 1 as printed: the Section 5.1 closing query names an owner, 'Natalia', who is not in the graph, and the Section 5.2 "only solution" is not the shortest one (a 5-edge path via t6 exists).

## Prior work

Not searched (quick depth). In the reading, the paper itself states the order rule and gives the single example; it cites the GQL and SQL/PGQ drafts and openCypher for the semantics, none of which we read. Whether later formal work (for example the LDBC formal semantics papers on GPML) measures how often the order matters is unknown to us.

## Outcomes

- Useful: a measured rate, with a 95% interval, of how often swapping the two steps changes the answer, by graph density, plus a confirmation that single-segment patterns never differ (a shortest walk between two nodes is always a trail).
- Tie: the rate is equal in sparse and dense graphs within 0.005.
- Failure: the evaluator disagrees with the paper on its own examples (it did not, apart from item 6), or the rate is too small to estimate at the cohort size (the discordant-tuple floor in PROTOCOL.md).
