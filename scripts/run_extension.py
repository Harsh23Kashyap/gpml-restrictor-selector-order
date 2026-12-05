"""Sealed evaluation runner. Refuses to start if the seal is broken and never overwrites a result."""
import json
import math
import os
import random
import statistics
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))
from prt import integrity  # noqa: E402
from gpml.extension import graph_rates, random_graph  # noqa: E402

CONDITIONS = {"sparse": (6, 9), "dense": (6, 15)}
EVAL_SEEDS = range(0, 49)
BOOT, BOOT_SEED = 10000, 7


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit(f"seal check failed: {broken}")
    run_dir = os.path.join(PKG, "results", "extension")
    progress = os.path.join(run_dir, "progress.jsonl")
    with integrity.open_new(os.path.join(run_dir, "started.json")) as f:
        json.dump({"started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, f)
    rows = {}
    for cond, (n, m) in CONDITIONS.items():
        rows[cond] = []
        for s in EVAL_SEEDS:
            r = graph_rates(random_graph(n, m, s))
            r["seed"] = s
            rows[cond].append(r)
            integrity.append_progress(progress, {"condition": cond, **r})
    rates = {c: [r["two_segment"]["rate"] for r in rows[c] if r["two_segment"]["rate"] is not None] for c in rows}
    diff = statistics.mean(rates["dense"]) - statistics.mean(rates["sparse"])
    se = math.sqrt(statistics.variance(rates["dense"]) / len(rates["dense"])
                   + statistics.variance(rates["sparse"]) / len(rates["sparse"]))
    rng = random.Random(BOOT_SEED)
    boots = sorted(statistics.mean(rng.choices(rates["dense"], k=len(rates["dense"])))
                   - statistics.mean(rng.choices(rates["sparse"], k=len(rates["sparse"]))) for _ in range(BOOT))
    summary = {
        "graphs": {c: len(rates[c]) for c in rates},
        "mean_rate": {c: statistics.mean(rates[c]) for c in rates},
        "discordant_total": {c: sum(r["two_segment"]["discordant"] for r in rows[c]) for c in rows},
        "eligible_total": {c: sum(r["two_segment"]["eligible"] for r in rows[c]) for c in rows},
        "one_segment_discordant_total": sum(r["one_segment"]["discordant"] for c in rows for r in rows[c]),
        "difference_dense_minus_sparse": diff,
        "normal_ci95": [diff - 1.96 * se, diff + 1.96 * se],
        "bootstrap_ci95": [boots[int(0.025 * BOOT)], boots[int(0.975 * BOOT) - 1]],
    }
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
