# Unit-norm decoders and Standard SAE consistency

An independent study of the synthetic experiment in "Mechanistic Interpretability Should Prioritize Feature Consistency in Sparse Autoencoders" (Song, Muhamed et al., ACL 2026, 2026.acl-long.99; arXiv 2505.20254), Section 4.2, Figures 1 and 2. It reproduces the paper's TopK against Standard SAE comparison at a smaller scale and tests one extension. A static site shows every data draw.

## Question

If the Standard SAE's decoder columns are projected to unit norm after every Adam step, does its final GT-MCC (matching of learned to true features) rise, paired by data draw?

## Finding

- Over 6 fresh data draws (seeds 1001 to 1006), 5 training seeds each, the mean change in final GT-MCC (unit-norm arm minus control) was -0.009, with a 95% t interval of -0.028 to +0.009. 1 of 6 draws went up and 5 went down. [clean rerun]
- Control: the released Standard SAE with unconstrained decoder norms, on the same draws, seeds and code path, ended at a mean final GT-MCC of 0.658, against 0.649 with unit-norm columns. [clean rerun]
- Under the rule sealed before the run this is a tie: the whole interval lies inside the plus or minus 0.03 margin. The registered target of +0.05 was missed.
- The mechanism check failed. Control decoder norms grew from 1.08 at the GT-MCC peak to 4.97 at step 30,000, but the drop from peak to final GT-MCC was about the same in both arms, 0.043 and 0.042. Holding the norms fixed did not remove the decline.
- Limit: every run used 5,000 samples at dimensions 8 and 16, not the released notebooks' 50,000 samples at 16 and 32, and one L1 coefficient (1e-2).

FINDINGS.md has the full result; CLAIMS.md and claims.json hold every sentence used on the site, with its evidence.

## What was reproduced, extended and built

- Reproduced, on one development draw (data seed 42, 5,000 samples, 5 training seeds): TopK ended at a mean final GT-MCC of 0.886 and Standard at 0.662, against 0.97 and 0.63 in Figure 1. The ordering reproduced; the size did not, because TopK missed the 0.90 tolerance set before the run. [actual local execution]
- Extended and measured: the unit-norm decoder arm against the released Standard SAE, 12 cells (6 draws by 2 arms), with the protocol, code and lock file sealed in results/freeze.json before the run.
- Checked: a validator written without importing the training code recomputed final GT-MCC from the 60 saved dictionaries and passed 16 of 16 checks; it rejected 10 of 10 corrupted inputs. [separately implemented local validation] A clean rerun of all 12 cells matched every numeric field exactly. [clean rerun]
- Built: website/, a static page with the question, the paper's result, ours with its interval and control, and a case bench for the 6 draws. Each draw can be exported as a JSON record, and website/tools/check_export.py accepts a record only when it matches the data file. [locally QA checked]

## Install and run

Python 3.11 and uv; no GPU.

```
cd environment && uv sync --python 3.11 && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py --out "$(mktemp -d)/extension-validation.json"
```

The tests take seconds; one initialization test is skipped when the released repository clone is absent. The validator takes about 3 seconds; it reads the saved cell files and their gzip receipts in results/extension/run-1/. To check a draw exported from the site, run `python3 website/tools/check_export.py <file>`.

Rerun the extension into a new directory (about 10 to 11 minutes of wall time with 3 workers on one laptop; one torch thread per cell):

```
environment/.venv/bin/python scripts/run_extension.py --out-dir results/extension/rerun-2
shasum -a 256 results/extension/run-1/summary.json results/extension/rerun-2/summary.json
```

The runner checks the seal first, refuses an existing run directory and never overwrites first results, so it stops with FileExistsError on results/extension-run.json after writing its summary.json. The seal check imports a module from the research toolkit that sits beside this folder in the original layout, so outside that layout the runner stops before training.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run build` writes dist/. `SITE_BASE` sets the base path (default `./`). `npm run preview` serves on 127.0.0.1.

## Evidence labels

`actual local execution` (ran here once), `separately implemented local validation` (recomputed by a validator that does not import the training code), `clean rerun` (the same command in a new directory matched), `locally QA checked` (browser checks, axe and Lighthouse on this laptop), `unrun` (not executed, with its command in FINDINGS.md).

## Limits

- Scale: 5,000 samples at dimensions 8 and 16; the released 50,000 samples at 16 and 32 are unrun (about 3.1 hours for TopK alone on this laptop).
- One L1 coefficient (1e-2) and one learning rate (1e-4) for both arms. With unit-norm columns the same coefficient is a different effective penalty.
- Codes are |N(0, 1)| as in the released generator. GT-MCC uses the release's signed cosine; the paper's absolute form is reported as a secondary measure.
- 6 data draws from one generator. TopK was run on the development draw only, not on the cohort.
- The paper's LLM experiments use a Standard SAE with a norm-weighted L1 term; this study covers the synthetic notebooks only.
- Prior work was not searched, so nothing here claims novelty.

## Licenses and credits

- Our code and text: MIT License (LICENSE).
- The paper's code, sae-feature-consistency at commit 32da471c, is Apache License 2.0; src/ reimplements its synthetic generator, SAE classes, MCC and training loop. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.
- The data are synthetic, generated by our code from fixed seeds.

## Assistance and affiliation

Built by Harsh Kashyap. An independent study, not affiliated with or endorsed by the paper's authors or their institutions.
