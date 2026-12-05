# Findings

Paper: Song, Muhamed et al., "Mechanistic Interpretability Should Prioritize Feature Consistency in Sparse Autoencoders", ACL 2026 (2026.acl-long.99), Section 4.2, Figures 1 and 2. Code: the authors' Apache-2.0 release at commit 32da471c. Every run was on one CPU laptop on 2026-12-01. The evidence label for each result is in brackets.

## Primary result

Question: if the Standard SAE's decoder columns are projected to unit norm after every Adam step, does its final GT-MCC rise, paired by data draw?

- Over 6 fresh data draws (seeds 1001 to 1006), 5 training seeds each, the mean change in final GT-MCC (unit-norm arm minus control) was -0.009, with a 95% t interval of -0.028 to +0.009. 1 of 6 draws went up and 5 went down: +0.012, -0.008, -0.001, -0.006, -0.012 and -0.041. [clean rerun]
- Verdict under the rule sealed before the run: tie. The whole interval lies inside the plus or minus 0.03 equivalence margin.
- The interval's half-width is 0.019, under the 0.046 the protocol planned for, so the result clears the precision floor and is not inconclusive.
- The registered target, a gain of at least +0.05, was missed.

## Control

- The control is the released Standard SAE with unconstrained decoder norms, on the same draws, seeds and code path. Mean final GT-MCC over the 6 draws: 0.658 for the control and 0.649 for the unit-norm arm. [clean rerun]
- Peak GT-MCC: 0.701 at mean step 7,333 for the control and 0.691 at mean step 11,450 for the unit-norm arm.
- Secondary measures, which do not enter the decision (control first, then unit-norm): final PW-MCC 0.656 and 0.676; final GT-MCC with the paper's absolute cosine 0.706 and 0.699; final L0 8.05 and 7.02 active features per sample, where the data have 3; final reconstruction loss 0.0005 and 0.0033.

## What failed

- The hypothesis. The protocol predicted that growing decoder norms weaken the L1 penalty late in training and cause the Standard SAE's decline after its peak. In the control the mean decoder column norm did grow, from 1.08 at the GT-MCC peak to 4.97 at step 30,000. But the drop from peak to final GT-MCC was about the same in both arms: 0.043 in the control and 0.042 with unit-norm columns. The gap, 0.001, is under the 0.01 the mechanism check required, so the check failed. Holding the norms fixed did not remove the decline.
- The +0.05 target, as above.
- The baseline size: TopK ended at 0.886, under the 0.90 tolerance set before the baseline ran (see the baseline section).

## Validation and rerun

- A validator written by a different agent, without importing the training code, regenerated the 6 true dictionaries and recomputed final GT-MCC from the 60 saved final dictionaries (12 cells of 5 seeds). Its values matched the logged ones to 1.1e-16, it passed 16 of 16 checks, the decision included, and it rejected 10 of 10 corrupted inputs. It checks the analysis, not the training. [separately implemented local validation]
- A clean rerun in a new directory, in the same locked environment, trained both arms on all 6 draws again. Every numeric field of the 12 cell files and the summary matched exactly (maximum absolute difference 0), and the verdict was again a tie. The first run took 10 min 18 s of wall time and the rerun 11 min 4 s. [clean rerun]

## Baseline, development draw only

Data seed 42, 5,000 samples, observed dimension 8, 16 features, 5 training seeds per SAE type. [actual local execution]

- TopK ended at a mean final GT-MCC of 0.886 (seed range 0.848 to 0.913) and Standard at 0.662 (0.602 to 0.694), against 0.97 and 0.63 in Figure 1. Every TopK seed ended above every Standard seed.
- The Standard SAE peaked at 0.716 at step 8,700 and fell to 0.662, against a reported peak of 0.72 and a final value of 0.63.
- PW-MCC kept the same order, 0.873 against 0.686.
- Against the tolerance set before the run: ordering reproduced, size not reproduced at this scale. TopK was still rising at step 30,000.

## Limits

- Scale: 5,000 samples at dimensions 8 and 16, the paper's stated dimensions, not the released notebooks' 50,000 samples at 16 and 32. TopK may come closer to 0.97 at full scale; that is unrun.
- One setting: both arms used the release's L1 coefficient of 1e-2 and learning rate of 1e-4. With columns held at unit norm, the same coefficient is a different effective penalty, and no other value was tried.
- Codes are |N(0, 1)| as in the released generator, not the signed Gaussians the text describes. GT-MCC uses the release's signed cosine; the paper's absolute form is a secondary measure.
- 6 data draws from one generator. The TopK reference comes from the one development draw; TopK was not run on the cohort.
- The paper's LLM experiments use a different Standard SAE, whose L1 term is weighted by the decoder column norms (the appendix passage that describes the SAE variants). This test covers the synthetic notebooks only.
- Prior work was not searched, so nothing here claims novelty.

## Unrun

Commands run from the package folder.

- Released-scale baseline, about 3.1 hours for TopK alone from a 300-step timing probe: `PYTHONPATH=../../toolkit python3 -m prt heavy -- environment/.venv/bin/python scripts/baseline.py --kind topk --n 16 --m 32 --N 50000 --out results/baseline/released-topk.json`, then the same with `--kind standard --out results/baseline/released-standard.json`.
- TopK on the cohort draws: `PYTHONPATH=../../toolkit python3 -m prt heavy -- environment/.venv/bin/python scripts/baseline.py --kind topk --data-seed 1001 --out results/baseline/cohort-1001-topk.json`, repeated for data seeds 1002 to 1006.
- Not implemented, so no command exists yet: a gradient-projection variant of the constraint, the norm-weighted L1 penalty of the release's April-update trainer, and an L1 coefficient sweep for the unit-norm arm.
