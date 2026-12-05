# Exposure ledger

What data and arms were seen before the seal. Evaluation cohort: data seeds 1001 to 1006, never generated before the seal.

| When (2026-12-01, local time) | Data | Arms | Steps | Purpose |
|---|---|---|---|---|
| about 22:20 | seed 42, dims 16 and 32, 10,000 and 50,000 samples | TopK, Standard | 300 | timing probe, stdout only |
| about 22:28 | seed 42, dims 8 and 16, 5,000 samples | TopK, Standard | 200 | thread-count timing, stdout only |
| 22:26 | seed 42, dims 8 and 16, 5,000 samples | TopK, Standard | about 1,000 | baseline attempt 1, aborted (results/baseline/attempt-1-aborted/) |
| 22:29 | seed 42, dims 8 and 16, 5,000 samples | TopK, Standard | 30,000 | development baseline (results/baseline/) |
| 22:34 to 22:38 | seeds 0, 1 and 7, 200 to 300 samples | Standard, Standard with unit-norm decoder | 15 to 20 | unit tests only; the unit-norm arm checked for norms, no MCC endpoint read |
| about 22:38 | seed 42, dims 8 and 16, 5,000 samples | TopK, Standard | 300 | replay check of the sealed code against the baseline, stdout only |

The unit-norm decoder arm was never trained on the development draw or on any cohort draw before the seal.
