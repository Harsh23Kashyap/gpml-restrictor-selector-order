# validate

- `validate_extension.py [run_dir]`: recomputes every summary field from `progress.jsonl` without importing our evaluator, checks seal hashes and runs 6 corruption tests. With no argument it reads `results/extension` and rewrites `results/extension-validation.json`; pass a copy to avoid that: `D="$(mktemp -d)" && cp -R results/extension "$D/" && python3 -B validate/validate_extension.py "$D/extension"`.
- `compare_rerun.py`: compares the clean rerun with the sealed run and rewrites `results/rerun.json`.
