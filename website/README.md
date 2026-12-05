# Study site: decoder norms and Standard SAE consistency

A static site with the paper's question and result, our reproduction, the unit-norm decoder extension and a case bench for its 6 data draws.

- `npm ci && npm run build` writes `dist/` with `index.html`, `404.html` and `data.json`. `SITE_BASE` sets the base path (default `./`).
- `build/project_data.py` writes `public/data.json` from claims.json and the saved extension run, after checking that the validation passed, its input hashes still match and the clean rerun matched.
- `npm run check` runs `build/check_projection.py`, which compares every field of `dist/data.json` back to claims.json and the run logs.
- `python3 website/tools/check_export.py <file>` (from the package folder) accepts an exported draw record only when it matches the data file.
- `claims-allow.txt` lists the structural numbers on the page (seed ids, chart ticks, a year, licence versions); every other number comes from claims.json.
- QA: `node ../../toolkit/qa/qa.mjs <package>` with `qa.config.json`.
