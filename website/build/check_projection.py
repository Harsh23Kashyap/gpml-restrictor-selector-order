"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if set(claims) != {c["id"] for c in data["claims"]}:
        problems.append("claim id sets differ")
    if data["summary"] != project_data.load("results/extension/summary.json"):
        problems.append("summary differs from results/extension/summary.json")
    if data["graphs"] != project_data.graphs():
        problems.append("graphs differ from results/extension/progress.jsonl")
    if data["walks"] != project_data.walks():
        problems.append("walks differ from results/logs")
    if data["progress_sha256"] != project_data.sha256(os.path.join(PKG, "results/extension/progress.jsonl")):
        problems.append("progress_sha256 differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for kind in ("sparse", "dense"):
        rows = [g for g in data["graphs"] if g["condition"] == kind]
        if sum(g["two_discordant"] for g in rows) != data["summary"]["discordant_total"][kind]:
            problems.append(f"{kind} discordant rows do not sum to the summary")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
