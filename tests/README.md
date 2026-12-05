# tests

`environment/.venv/bin/python -m pytest -q tests` from the package folder runs 10 tests.

- `test_sae_synth.py` (6): data shapes, sparsity and determinism; MCC of 1 under permutation and positive scaling; stacked models train independently; the unit-norm projection holds during training; initial weights match the release classes; the decision rule's outcomes.
- `test_runner.py` (4): the seal check without a seal; the runner refuses to run when the seal check fails; it refuses to reuse a run directory; the cohort is fixed and disjoint from the development draw.

The initialization test reads the released repository clone and is skipped when that clone is absent.
