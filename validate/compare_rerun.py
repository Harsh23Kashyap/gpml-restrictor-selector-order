"""Compare the clean rerun (results/rerun-1/pkg/results/extension) with the sealed run by PROTOCOL.md's exact rule; write results/rerun.json."""
import gzip
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
A = os.path.join(PKG, "results", "extension")
B = os.path.join(PKG, "results", "rerun-1", "pkg", "results", "extension")


def rows(d):
    with open(os.path.join(d, "progress.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    with open(os.path.join(A, "summary.json")) as f:
        sa = json.load(f)
    with open(os.path.join(B, "summary.json")) as f:
        sb = json.load(f)
    diffs = [f"summary.{k}: {sa.get(k)} vs {sb.get(k)}" for k in sorted(set(sa) | set(sb)) if sa.get(k) != sb.get(k)]
    ra, rb = rows(A), rows(B)
    if len(ra) != len(rb):
        diffs.append(f"progress rows {len(ra)} vs {len(rb)}")
    diffs += [f"progress row {i}: {x} vs {y}" for i, (x, y) in enumerate(zip(ra, rb)) if x != y]
    with gzip.open(os.path.join(PKG, "results", "rerun-1", "rerun-receipt.json.gz"), "rt") as f:
        receipt = json.load(f)
    record = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from uv.lock, no rebuild); python -B with "
                        "PYTHONDONTWRITEBYTECODE=1 and PYTHONNOUSERSITE=1; other PYTHON* variables removed; the "
                        "unmodified sealed runner and code copied to results/rerun-1/pkg, seal check passed there; "
                        "the code uses no on-disk cache"),
        "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                     "python3 ./scripts/rerun_clean.py",
                     "python3 -B validate/compare_rerun.py"],
        "exit_code": receipt.get("returncode"),
        "compared": [f"summary.{k}" for k in sorted(sa)] + [f"progress.jsonl rows 0..{len(ra) - 1} (all fields, both segments, both conditions)"],
        "excluded_fields": ["started.json timestamp", "wall time"],
        "tolerances": {"all compared fields": "exact (PROTOCOL.md, Rerun tolerance)"},
        "matched": not diffs and receipt.get("returncode") == 0,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "differences": diffs[:10]}, indent=1))


if __name__ == "__main__":
    main()
