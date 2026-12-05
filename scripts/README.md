# scripts

- `run_extension.py`: the sealed extension runner (12 cells: 6 data draws by 2 arms). It checks the seal first, refuses an existing run directory and writes one gzip receipt per cell. `--out-dir` picks a new run directory; `--workers` sets parallel cells (default 3).
- `baseline.py`: the development-draw baseline for one SAE type (5 training seeds, data seed 42). It refuses to overwrite its outputs.
- `probe_timing.py`: times a short training probe per arm; prints to stdout only.
- `run_receipt.py`: runs one command and keeps a gzip receipt with stdout, stderr, exit code and seconds.

Run them from the package folder with `environment/.venv/bin/python`.
