"""Independent validator for results/extension/. Reads raw outputs and PROTOCOL.md rules only; imports no producer code.

Usage: python3 validate/validate_extension.py [run_dir]   (default results/extension)
Writes results/extension-validation.json when run on the default directory.
"""
import copy
import hashlib
import json
import math
import os
import random
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SEEDS = list(range(49))
CONDS = ("sparse", "dense")
MAX_TRIPLES, MAX_PAIRS = 120, 30  # 6 nodes: 6*5*4 ordered triples, 6*5 ordered pairs
BOOT, BOOT_SEED = 10000, 7
FLOOR, MARGIN = 10, 0.005


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(run_dir):
    with open(os.path.join(run_dir, "progress.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(run_dir, "summary.json")) as f:
        summary = json.load(f)
    return rows, summary


def recompute(rows):
    by = {c: [r for r in rows if r["condition"] == c] for c in CONDS}
    rates = {}
    for c in CONDS:
        rates[c] = [r["two_segment"]["discordant"] / r["two_segment"]["eligible"]
                    for r in by[c] if r["two_segment"]["eligible"] > 0]
    diff = statistics.mean(rates["dense"]) - statistics.mean(rates["sparse"])
    se = math.sqrt(statistics.variance(rates["dense"]) / len(rates["dense"])
                   + statistics.variance(rates["sparse"]) / len(rates["sparse"]))
    rng = random.Random(BOOT_SEED)
    boots = sorted(statistics.mean(rng.choices(rates["dense"], k=len(rates["dense"])))
                   - statistics.mean(rng.choices(rates["sparse"], k=len(rates["sparse"]))) for _ in range(BOOT))
    return {
        "graphs": {c: len(rates[c]) for c in CONDS},
        "dropped_graphs": {c: len(by[c]) - len(rates[c]) for c in CONDS},
        "mean_rate": {c: statistics.mean(rates[c]) for c in CONDS},
        "discordant_total": {c: sum(r["two_segment"]["discordant"] for r in by[c]) for c in CONDS},
        "eligible_total": {c: sum(r["two_segment"]["eligible"] for r in by[c]) for c in CONDS},
        "one_segment_discordant_total": sum(r["one_segment"]["discordant"] for r in rows),
        "difference_dense_minus_sparse": diff,
        "normal_ci95": [diff - 1.96 * se, diff + 1.96 * se],
        "bootstrap_ci95": [boots[int(0.025 * BOOT)], boots[int(0.975 * BOOT) - 1]],
    }


def verdict(rec):
    lo_n, hi_n = rec["normal_ci95"]
    lo_b = rec["bootstrap_ci95"][0]
    if rec["discordant_total"]["dense"] < FLOOR or (lo_n > 0) != (lo_b > 0):
        return "inconclusive"
    if lo_n > 0:
        return "dense higher"
    if -MARGIN <= lo_n and hi_n <= MARGIN:
        return "tie"
    return "inconclusive"


def validate(rows, summary):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("98 rows", len(rows) == 98, f"{len(rows)} rows")
    for c in CONDS:
        seeds = [r.get("seed") for r in rows if r.get("condition") == c]
        add(f"{c}: seeds 0..48 once each, ascending", seeds == SEEDS, f"{len(seeds)} rows")
    add("only the two sealed conditions", all(r.get("condition") in CONDS for r in rows))
    add("file order sparse block then dense block",
        [r["condition"] for r in rows] == ["sparse"] * 49 + ["dense"] * 49)
    bad = []
    for r in rows:
        for seg, cap in (("two_segment", MAX_TRIPLES), ("one_segment", MAX_PAIRS)):
            s = r[seg]
            e, d = s["eligible"], s["discordant"]
            expect = None if e == 0 else d / e
            if not (0 <= d <= e <= cap) or s["rate"] != expect:
                bad.append(f"{r['condition']}/{r['seed']}/{seg}")
    add("per-row identities 0 <= discordant <= eligible <= cap and rate = discordant/eligible",
        not bad, ", ".join(bad[:5]))
    if bad or len(rows) != 98:
        return checks, None
    rec = recompute(rows)
    for key in ("graphs", "mean_rate", "discordant_total", "eligible_total",
                "one_segment_discordant_total", "difference_dense_minus_sparse", "normal_ci95", "bootstrap_ci95"):
        add(f"summary.{key} equals recomputation (exact)", summary.get(key) == rec[key],
            f"reported {summary.get(key)}, recomputed {rec[key]}")
    add("no graph dropped", rec["dropped_graphs"] == {"sparse": 0, "dense": 0}, str(rec["dropped_graphs"]))
    add("mechanism check: 0 single-segment discordant tuples", rec["one_segment_discordant_total"] == 0)
    add("dense discordant floor >= 10", rec["discordant_total"]["dense"] >= FLOOR, str(rec["discordant_total"]["dense"]))
    rec["verdict"] = verdict(rec)
    add("protocol verdict", True, rec["verdict"])
    return checks, rec


def corruptions(rows):
    out = []

    def mutate(name, fn):
        bad = copy.deepcopy(rows)
        fn(bad)
        out.append((name, bad))

    def reorder(b):
        b[50], b[51] = b[51], b[50]

    def score(b):
        r = next(r for r in b if r["condition"] == "dense" and r["two_segment"]["discordant"] > 0)
        r["two_segment"]["discordant"] -= 1
        r["two_segment"]["rate"] = r["two_segment"]["discordant"] / r["two_segment"]["eligible"]

    def membership(b):
        b[60]["seed"] = 1000

    def drop(b):
        del b[70]

    def label(b):
        b[10]["condition"] = "dense"

    def rate_only(b):
        b[80]["two_segment"]["rate"] += 0.01

    for name, fn in (("reorder two dense rows", reorder), ("score change: one dense discordant count minus 1", score),
                     ("membership change: dense seed 11 replaced by dev seed 1000", membership),
                     ("membership change: one dense row removed", drop),
                     ("label flip: sparse seed 10 labelled dense", label),
                     ("score change: one rate edited, counts kept", rate_only)):
        mutate(name, fn)
    return out


def main():
    run_dir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")
    rows, summary = load(run_dir)
    checks, rec = validate(rows, summary)
    # Seal: every sealed file still hashes to its recorded digest.
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    drift = [p for p, h in seal["files"].items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files unchanged (sha256)", "ok": not drift, "detail": ", ".join(drift)})
    tests = []
    for name, bad in corruptions(rows):
        bchecks, _ = validate(bad, summary)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in bchecks)})
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    rel = os.path.relpath(run_dir, PKG)
    report = {
        "validator": "validate/validate_extension.py",
        "inputs": {f"{rel}/progress.jsonl": sha256(os.path.join(run_dir, "progress.jsonl")),
                   f"{rel}/summary.json": sha256(os.path.join(run_dir, "summary.json"))},
        "passed": passed, "checks": checks, "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec and rec["difference_dense_minus_sparse"], **(rec or {})},
    }
    if rel == os.path.join("results", "extension"):
        with open(os.path.join(PKG, "results", "extension-validation.json"), "w") as f:
            json.dump(report, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
