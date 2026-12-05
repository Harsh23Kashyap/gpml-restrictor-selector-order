# Exposure ledger

Every look at data or results before and after the seal.

| Date | What was run | Data seen | Before or after seal |
|---|---|---|---|
| 2026-12-01 | baseline: Figure 1 worked examples (src/gpml/claims.py) | all 9 reported items; the paper graph only | before |
| 2026-12-01 | scripts/dev_power.py, development slice seeds 1000 to 1009 per condition | per-graph discordance rates, sparse mean 0.0031, dense mean 0.0148 | before |
| 2026-12-01 | pytest tests/ (10 tests) | Figure 1 claims, one random graph seed 3 (5 nodes, 8 edges) | before |
| 2026-12-01 | sealed extension, scripts/run_extension.py, seeds 0 to 48 per condition (98 graphs) | per-graph rates, summary.json: difference 0.0024, normal 95% CI -0.0020 to 0.0067 | after |
