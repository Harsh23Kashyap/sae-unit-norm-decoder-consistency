# Data and licenses

## Data

- All data are synthetic. src/sae_synth.py generates them from fixed seeds, following generate_data.py in the paper's release: unit-norm true dictionaries, k = 3 active features per sample, codes drawn as |N(0, 1)|. The development draw is data seed 42; the cohort is data seeds 1001 to 1006; each draw has 5,000 samples at observed dimension 8 with 16 true features.
- No external dataset, model weights or pretrained checkpoint was downloaded or used.
- results/ holds outputs of our runs: cell files, summaries, validation and rerun records. They are released under the MIT License with our code.

## Code and text

| Item | License | Use here |
|---|---|---|
| Our code and text | MIT (LICENSE) | everything in src/, scripts/, tests/, validate/, website/ and the documents |
| sae-feature-consistency, commit 32da471c | Apache License 2.0 | reimplemented in src/; validate/ follows its draw order and MCC definition; no file copied |
| numpy 2.2.6, scipy 1.15.3, torch 2.6.0 | BSD-3-Clause (wheel metadata) | runtime dependencies, installed from environment/uv.lock |
| pytest 8.4.2 | MIT | tests |
| Vite 7.3.8 | MIT | builds the site, not loaded by it |
| TypeScript 5.9.3 | Apache License 2.0 | type-checks the site, not loaded by it |
| unslop, commit 620163e | CC BY 4.0 | design checklist only; no text or code copied |

## Paper

The paper (ACL 2026, 2026.acl-long.99; arXiv 2505.20254) is cited, not redistributed. Its figures are not reproduced on the site; the site shows the reported numbers with the citation.

Full notices are in THIRD_PARTY_NOTICES.md.
