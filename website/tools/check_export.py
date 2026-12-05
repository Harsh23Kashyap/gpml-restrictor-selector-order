"""Check a bench export against the site's data.json and the validated run rows. Exit 0 only if every field ties back."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    exp = json.load(open(path))
    data_path = os.path.join(SITE, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(SITE, "public", "data.json")
    data = json.load(open(data_path))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    rows = {}
    for line in open(os.path.join(PKG, "results", "extension", "progress.jsonl")):
        if line.strip():
            r = json.loads(line)
            rows[(r["condition"], r["seed"])] = r
    graphs = exp.get("graphs", [])
    if len(graphs) != 2:
        problems.append("export should hold the selected graph and the compared graph")
    for g in graphs:
        src = rows.get((g.get("condition"), g.get("seed")))
        if not src:
            problems.append(f"graph {g.get('condition')} seed {g.get('seed')} is not in the run")
            continue
        want = (src["two_segment"]["eligible"], src["two_segment"]["discordant"], src["one_segment"]["eligible"], src["one_segment"]["discordant"])
        got = (g.get("two_eligible"), g.get("two_discordant"), g.get("one_eligible"), g.get("one_discordant"))
        if want != got:
            problems.append(f"graph {g['condition']} seed {g['seed']}: counts {got} differ from the run {want}")
        if abs(g.get("two_rate", -1) - src["two_segment"]["rate"]) > 1e-12:
            problems.append(f"graph {g['condition']} seed {g['seed']}: rate differs from the run")
    digest = hashlib.sha256(open(os.path.join(PKG, "results", "extension", "progress.jsonl"), "rb").read()).hexdigest()
    if exp.get("progress_sha256") != digest:
        problems.append("progress_sha256 does not match results/extension/progress.jsonl")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
