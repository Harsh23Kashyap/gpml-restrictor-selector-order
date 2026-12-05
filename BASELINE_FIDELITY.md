# Baseline fidelity

Written 2026-12-01 before the baseline ran. The authors released no code, outputs or logs, so the baseline is our own evaluator (`src/gpml/`) run on the paper's Figure 1 graph. Evidence label for the run: actual local execution of our own implementation.

## Reported

All from arXiv 2112.06217v1 (source files sr.tex and de.tex), on the Figure 1 graph:

1. Section 5.1: `Dave -[:Transfer]->* Aretha` with no restrictor has infinitely many matches.
2. Section 5.1: with TRAIL, 3 bindings, each listed.
3. Section 5.1: ANY SHORTEST returns 1 binding, (a6,t5,a3,t2,a2).
4. Section 5.1: ALL SHORTEST TRAIL `Dave ->* Aretha ->* Mike` returns 2 bindings of 7 edges, listed; the 5-edge walk (a6,t5,a3,t2,a2,t3,a4,t4,a6,t5,a3) is shorter but not a trail.
5. Section 5.1 closing example: a shortest solution (a5,t8,a1,t1,a3,t7,a5,t8,a1) exists, so ALL SHORTEST has a result and TRAIL has none. The query names owner 'Natalia', who is not in Figure 1; the listed path starts at a5 (Charles).
6. Section 5.2: ALL SHORTEST `Scott ->+ (blocked) ->+ Charles` with the blocked test inside the pattern: "the only solution" is (a1,t1,a3,t2,a2,t3,a4,t4,a6,t5,a3,t7,a5), 6 edges.
7. Section 5.2: same with the test as a final WHERE: selector output (a1,t1,a3,t7,a5), then 0 results.
8. Section 6 running example under TRAIL: matches only for n = 4 and n = 7 transfers; 4 path bindings; 2 after reduction and deduplication; 4 under multiset alternation; the two n = 7 bindings repeat a3 and would fail ACYCLIC.
9. Section 6: with ALL SHORTEST instead of TRAIL, 1 reduced binding (n = 4), endpoints a4 and c2.

## Ours

- Own Python evaluator, not the authors' implementation; it covers directed chain patterns, TRAIL, ACYCLIC, SIMPLE, ANY SHORTEST, ALL SHORTEST, deduplication and multiset alternation.
- "Infinitely many" cannot be enumerated; we check that the count of distinct walks keeps growing with the length cap (count at cap 20 above the TRAIL count).
- Unrestricted selector queries are enumerated up to k(|V| minus 1) plus the segment minimums, a bound no shortest walk exceeds.
- The closing example is evaluated twice: as printed (owner 'Natalia', expected 0 matches because nobody has that name) and with p bound to Charles, the owner of a5, which is our reading and is labelled as such.
- Graph: Transfer endpoints from the TikZ `\path` list in pg.tex; the t4 to t8 ids are assigned by box position. Undirected hasPhone and signInWithIP edges are omitted because no `->` pattern can use them.

## Tolerance

The claims are exact counts and exact paths on a fixed 8-node graph, so the tolerance is zero: every count and every listed path must match exactly. Any mismatch is a discrepancy, checked against the figure source before it is reported; we do not change the evaluator to fit a printed number.

## Verdict

Run 2026-12-01 (actual local execution of our evaluator, 0.10 s; output in results/logs/baseline-run1.json, receipt results/logs/baseline-receipt.json.gz, a second run gave byte-identical output). 8 of 9 reported items match exactly; 1 does not.

- Item 1: the number of distinct walks grows without bound (203 walks up to 20 edges against 3 trails). Match.
- Item 2: 3 TRAIL bindings, the same 3 paths as printed. Match. ACYCLIC keeps 2, dropping the one that repeats a3, as the text says.
- Item 3: 1 binding, (a6,t5,a3,t2,a2). Match.
- Item 4: 2 bindings, both 7 edges, the same 2 paths; ALL SHORTEST over walks followed by a trail filter returns 0, because the only 5-edge walk repeats t5. Match.
- Item 5: with p bound to Charles (our reading), ALL SHORTEST returns exactly (a5,t8,a1,t1,a3,t7,a5,t8,a1) and TRAIL returns 0. Match under that reading. As printed ('Natalia') the query has 0 matches on Figure 1, so the printed name is a typo or a leftover from another graph; we cannot tell which.
- Item 6: discrepancy. Our only shortest solution is (a1,t1,a3,t2,a2,t3,a4,t4,a6,t6,a5), 5 edges, not the printed 6-edge path. It uses t6 (a6 to a5). The paper itself treats t6 as an a6 to a5 transfer: the TRAIL answer of item 2 contains (a6,t6,a5) and Section 6 rejects t6 only for its 4M amount. Neither 5.2 query filters on amount, so the printed path is a valid solution but not a shortest one. Kept as a reported discrepancy; the evaluator was not changed.
- Item 7: selector output (a1,t1,a3,t7,a5), then 0 results. Match.
- Item 8: matches only for n = 4 and n = 7; 4 path bindings; 2 after deduplication; 4 under multiset alternation. Match. Under ACYCLIC our evaluator keeps 0 of 4, not 2: every binding starts and ends its transfer loop at a4, so a4 repeats. The paper only says the n = 7 bindings would be dropped, which is true; it does not say the n = 4 ones survive.
- Item 9: 1 reduced binding (a4,t4,a6,t5,a3,t2,a2,t3,a4,li4,c2), endpoints a4 and c2. Match.

Decision: the baseline is within tolerance on 8 of 9 items and the pipeline is fit for the extension. Item 6 is recorded as an inconsistency in the paper's example, checked against the figure source, not as a fault of the evaluator.
