# Paper selection

Speed-first shortlist: 2 candidates, assessed in order, first to pass the gate wins. Checked 2026-12-01.

## Candidate 1: Graph Pattern Matching in GQL and SQL/PGQ

- Venue and year: ACM SIGMOD 2022 (venue per OpenAlex); arXiv 2112.06217v1, 12 Dec 2021.
- Authors: 18. Alin Deutsch is first author, affiliation "UCSD & TigerGraph" in the arXiv source. Co-authors include Nadime Francis (LIGM, U Eiffel), Leonid Libkin (U Edinburgh, ENS-Paris, Neo4j), Wim Martens (U Bayreuth), Filip Murlak (U Warsaw), Domagoj Vrgoč (PUC Chile), and members from Neo4j, Oracle, Google, DataStax and TigerGraph.
- Open access: https://arxiv.org/abs/2112.06217, license CC BY 4.0 (stated on the arXiv abstract page).
- Code: none released. This is a language-design paper. The reproduction would be our own Python evaluator of the paper's matching semantics.
- Data: the example property graph of Figure 1 (6 accounts, 8 transfers, 2 places, phones and IPs), fully specified in the TikZ source of the arXiv bundle; covered by the paper's CC BY 4.0 license.
- Feasibility gate:
  - Authorship: pass (first author, UCSD affiliation in the paper).
  - Access: pass (arXiv source and PDF downloaded).
  - Artifact: no official code; the result is a set of stated result counts on a fixed example, which a small Python program can check. Pass for a correctness claim, labelled as our own implementation.
  - Data: pass (public, inside the paper).
  - Compute fit: pass. Python standard library (pytest from pip for tests) on a graph with 14 nodes and fewer than 40 edges; a run is estimated at seconds (unrun), so the run plus a clean rerun fit well under 30 minutes.
  - Scale: the claims are exact counts on the paper's own graph, so no downscaling is needed. A random-graph extension can grow the graph while staying on CPU.
  - Result: PASS.
- Reproducible claims (result counts, Sections 5.1 and 6):
  - TRAIL Dave to Aretha over Transfer edges: 3 bindings; ANY SHORTEST: 1 binding.
  - ALL SHORTEST TRAIL Dave to Aretha to Mike: 2 bindings.
  - Running example (Jay, transfers over 5M, City or Country): rigid patterns match only for n = 4 and n = 7, giving 4 path bindings, 2 after reduction and deduplication; ACYCLIC would drop the two n = 7 bindings; multiset alternation keeps 4; ALL SHORTEST keeps 1.
- Substance scores: scientific value 18/30 (a standards summary, not a new algorithm, but its semantics are the core of two ISO languages); centrality 22/25 (first author, his area of query languages); headroom 14/20 (the examples are small; checking restrictor and selector interaction on larger graphs is open); scale invariance 13/15 (counts are exact and do not depend on hardware); application and fit 7/10. Total 74/100.

## Candidate 2: Chasing Parallelism in Aggregating Graph Queries

- Venue and year: Tannen's Festschrift, OASIcs volume 119, 2024; DOI 10.4230/OASIcs.Tannen.5.
- Authors: Alin Deutsch, sole author (OpenAlex lists University of California San Diego).
- Open access: https://drops.dagstuhl.de/storage/01oasics/oasics-vol119-tannens-festschrift/OASIcs.Tannen.5/OASIcs.Tannen.5.pdf
- Not screened further: Candidate 1 passed the gate first, so the rule "take the first that passes" stopped here. Code, data and license were not checked.

## Chosen paper

Chosen paper: Graph Pattern Matching in GQL and SQL/PGQ (arXiv 2112.06217v1, SIGMOD 2022). It passed the gate first, with a correctness and result-count claim that runs in seconds in a pip-only Python setup, which is the preferred shape for a query-language paper. No wall-clock timing is involved.
