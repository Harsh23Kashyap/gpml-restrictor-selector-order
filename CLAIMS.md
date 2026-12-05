# Claims

Each claim below appears in claims.json with its evidence pointer and label.

- C1 (actual local execution, clean rerun): On 49 sparse and 49 dense 6-node random graphs, swapping the order of TRAIL and ALL SHORTEST changed the answer for 9 of 1,288 eligible two-segment tuples in sparse graphs and 28 of 4,088 in dense graphs. Evidence: results/extension/summary.json, results/rerun.json.
- C2 (actual local execution): The dense minus sparse difference in mean per-graph discordance rate was 0.0024, 95% interval -0.0020 to 0.0067, so the result is inconclusive. Evidence: results/extension/summary.json.
- C3 (actual local execution): The single-segment control gave 0 discordant tuples on the same 98 graphs. Evidence: results/extension/summary.json.
- C4 (actual local execution): Our evaluator reproduced 8 of 9 reported items from the paper's Figure 1 examples exactly. Evidence: BASELINE_FIDELITY.md, results/logs/baseline-run1.json.
- C5 (actual local execution): In our transcription of Figure 1, the Section 5.2 query has a 5-edge shortest solution through t6, where the paper prints a 6-edge path as the only solution. Evidence: results/logs/baseline-run1.json.
- C6 (separately implemented local validation): A separate validator recomputed all 8 summary fields exactly and rejected 6 of 6 corruption tests. Evidence: results/extension-validation.json.
