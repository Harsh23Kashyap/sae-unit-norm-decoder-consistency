# validate

- `validate_extension.py`: recomputes final GT-MCC from the saved dictionaries of results/extension/run-1 against true dictionaries regenerated with the released draw order, then the paired differences and the decision. It imports nothing from src/ or scripts/. `--out` sets the output file (default results/extension-validation.json). About 3 seconds.
- `compare_rerun.py`: compares results/extension/rerun-1 with the first run by the rerun rule in PROTOCOL.md (final GT-MCC within 1e-6 per cell, same verdict) and writes results/rerun.json, refusing to overwrite it.
