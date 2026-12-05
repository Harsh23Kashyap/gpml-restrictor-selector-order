# scripts

- `run_extension.py`: the sealed run (about 10 minutes on one CPU). Refuses to run if a sealed file changed or `results/extension/` exists.
- `rerun_clean.py`: copies the sealed code to `results/rerun-1/pkg` and reruns it there.
- `dev_power.py`: the development slice (seeds 1000 to 1009) used to size the cohort.
- `site_walks.py`: writes `results/logs/site-walks.json`, the walk shown on the site.
