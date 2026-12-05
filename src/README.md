# src

- `sae_synth.py`: the synthetic data generator, the Standard and TopK SAE classes, MCC and the training loop, reimplemented from the paper's Apache-2.0 release at commit 32da471c. The five training seeds of one arm train as one stacked tensor; the unit-norm arm projects decoder columns to norm 1 after every Adam step.
- `analysis.py`: the primary endpoint, the 95% t interval and the decision rule fixed in PROTOCOL.md.

Both files are sealed in results/freeze.json; any edit breaks the seal check.
