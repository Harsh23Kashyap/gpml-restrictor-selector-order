"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PAPER = "Graph Pattern Matching in GQL and SQL/PGQ"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def graphs():
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results/extension/progress.jsonl")) if line.strip()]
    return [{"condition": r["condition"], "seed": r["seed"],
             "two_eligible": r["two_segment"]["eligible"], "two_discordant": r["two_segment"]["discordant"], "two_rate": r["two_segment"]["rate"],
             "one_eligible": r["one_segment"]["eligible"], "one_discordant": r["one_segment"]["discordant"]} for r in rows]


def walks():
    base = load("results/logs/baseline-run1.json")
    short = load("results/logs/site-walks.json")
    return {"trail_first": base["5.1 ALL SHORTEST TRAIL Dave->*Aretha->*Mike paths"],
            "shortest_first": [w["path"] for w in short["walks"]],
            "shortest_first_trails": base["5.1 ALL SHORTEST walks Dave->*Aretha->*Mike, then keep trails"],
            "paper_5_2": ["a1", "t1", "a3", "t2", "a2", "t3", "a4", "t4", "a6", "t5", "a3", "t7", "a5"],
            "ours_5_2": base["5.2 prefilter ALL SHORTEST Scott->+blocked->+Charles"][0]}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "paper": PAPER,
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "summary": load("results/extension/summary.json"), "graphs": graphs(), "walks": walks(),
            "progress_sha256": sha256(os.path.join(PKG, "results/extension/progress.jsonl"))}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
