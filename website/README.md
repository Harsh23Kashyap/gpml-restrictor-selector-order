# website

Static site for this study (Vite and TypeScript, no framework). Design notes in `UI-SPEC.md`.

- `npm ci && npm run build`: regenerates `public/data.json` from `results/` (`build/project_data.py`) and writes `dist/`.
- `npm run check`: compares every projected field back to the results (projection check PASS).
- `npm run preview`: serves `dist/` on 127.0.0.1.
- `SITE_BASE`: the path the host serves the site under (default `./`).
- `tools/check_export.py <file>`: checks a JSON export from the graph bench.
