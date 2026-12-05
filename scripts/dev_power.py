"""Development-slice check, run before the seal: seeds 1000 to 1009 per condition, never used in evaluation."""
import json
import statistics
import sys
import time

sys.path.insert(0, __file__.rsplit("/scripts/", 1)[0] + "/src")
from gpml.extension import graph_rates, random_graph  # noqa: E402

CONDITIONS = {"sparse": (6, 9), "dense": (6, 15)}
DEV_SEEDS = range(1000, 1010)

out = {}
for cond, (n, m) in CONDITIONS.items():
    t0 = time.time()
    rows = [graph_rates(random_graph(n, m, s)) for s in DEV_SEEDS]
    two = [r["two_segment"]["rate"] for r in rows if r["two_segment"]["rate"] is not None]
    one = [r["one_segment"]["discordant"] for r in rows]
    out[cond] = {"graphs": len(rows), "graphs_with_eligible_two_segment": len(two),
                 "mean_rate": statistics.mean(two), "sd_rate": statistics.stdev(two),
                 "one_segment_discordant_total": sum(one), "seconds": round(time.time() - t0, 2),
                 "per_graph_two_segment": [r["two_segment"] for r in rows]}
sd = (out["sparse"]["sd_rate"] ** 2 + out["dense"]["sd_rate"] ** 2) ** 0.5
out["graphs_per_condition_for_halfwidth_0.03"] = int((1.96 * sd / 0.03) ** 2) + 1
print(json.dumps(out, indent=1))
