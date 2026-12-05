# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. The same text is in claims.json.

## C1

- Text: Projecting the Standard SAE's decoder columns to unit norm changed its final GT-MCC by -0.009 on average over 6 fresh data draws, with a 95% interval of -0.028 to +0.009.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/decision/mean_difference, results/extension/run-1/summary.json#/decision/ci95, results/rerun.json#/matched
- Display values: -0.009, 6, 95, -0.028, +0.009

## C2

- Text: 1 of 6 draws went up and 5 went down: +0.012, -0.008, -0.001, -0.006, -0.012 and -0.041 for data seeds 1001 to 1006.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/decision/differences, results/extension/run-1/summary.json#/decision/positive, results/extension/run-1/summary.json#/decision/negative
- Display values: 1, 6, 5, +0.012, -0.008, -0.001, -0.006, -0.012, -0.041, 1001, 1006

## C3

- Text: Under the rule sealed before the run, that is a tie: the whole interval lies inside the plus or minus 0.03 margin, and the +0.05 target was missed.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/decision/verdict, results/extension-run.json#/primary_result/target_met, PROTOCOL.md#analysis-plan
- Display values: 0.03, +0.05

## C4

- Text: The interval's half-width, 0.019, is under the 0.046 the protocol planned for, so the tie is not a precision failure.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/decision/ci95, PROTOCOL.md#analysis-plan
- Display values: 0.019, 0.046

## C5

- Text: The control, the released Standard SAE with unconstrained decoder norms, ended at a mean final GT-MCC of 0.658, against 0.649 with unit-norm columns.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/cells
- Display values: 0.658, 0.649

## C6

- Text: In the control, the mean decoder column norm grew from 1.08 at the GT-MCC peak to 4.97 at step 30,000.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/cells, results/extension/run-1/summary.json#/decision/mechanism/control_norm_final_minus_peak
- Display values: 1.08, 4.97, 30,000

## C7

- Text: The drop from peak to final GT-MCC was about the same in both arms, 0.043 in the control and 0.042 with unit-norm columns; the gap, 0.001, is under the 0.01 the mechanism check required.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/cells, results/extension/run-1/summary.json#/decision/mechanism/decline_control_minus_treated
- Display values: 0.043, 0.042, 0.001, 0.01

## C8

- Text: Peak GT-MCC was 0.701 at mean step 7,333 in the control and 0.691 at mean step 11,450 with unit-norm columns.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/cells
- Display values: 0.701, 7,333, 0.691, 11,450

## C9

- Text: Outside the decision, final PW-MCC was 0.656 in the control and 0.676 with unit-norm columns, final L0 was 8.05 and 7.02 against 3 true active features, and final reconstruction loss was 0.0005 and 0.0033.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/cells
- Display values: 0.656, 0.676, 0, 8.05, 7.02, 3, 0.0005, 0.0033

## C10

- Text: With the paper's absolute cosine, final GT-MCC was 0.706 in the control and 0.699 with unit-norm columns.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/cells
- Display values: 0.706, 0.699

## C11

- Text: A separately written validator recomputed final GT-MCC from the 60 saved dictionaries, matched the logged values to 1.1e-16, passed 16 of 16 checks and rejected 10 of 10 corrupted inputs.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 60, 1.1e-16, 16, 10

## C12

- Text: A clean rerun of all 12 cells in a new directory reproduced every numeric result exactly, with a maximum absolute difference of 0, and the same tie verdict.
- Label: clean rerun
- Evidence: results/rerun.json#/max_abs_difference, results/rerun.json#/verdicts
- Display values: 12, 0

## C13

- Text: On one development draw with 5,000 samples, the TopK SAE ended at a mean GT-MCC of 0.886 and the Standard SAE at 0.662, against 0.97 and 0.63 reported in Figure 1.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict, results/baseline/dev-topk.json, results/baseline/dev-standard.json
- Display values: 5,000, 0.886, 0.662, 0.97, 0.63, 1

## C14

- Text: The ordering reproduced and every TopK seed ended above every Standard seed, but the size did not: TopK missed the 0.90 tolerance set before the run.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict
- Display values: 0.90

## C15

- Text: The Standard SAE peaked at 0.716 at step 8,700 and fell to 0.662, against a reported peak of 0.72 and a final value of 0.63.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict, results/baseline/dev-standard.json
- Display values: 0.716, 8,700, 0.662, 0.72, 0.63

## C16

- Text: In this setting, letting decoder norms grow does not account for the Standard SAE's lower GT-MCC.
- Label: clean rerun
- Evidence: results/extension/run-1/summary.json#/decision, results/rerun.json#/matched
- Display values: none

## C17

- Text: All runs used 5,000 samples at dimensions 8 and 16; the released notebooks' 50,000 samples at dimensions 16 and 32, about 3.1 hours for TopK alone on this laptop, are unrun.
- Label: unrun
- Evidence: BASELINE_FIDELITY.md#ours, PROTOCOL.md#unrun
- Display values: 5,000, 8, 16, 50,000, 32, 3.1

## C18

- Text: TopK on the 6 cohort draws, a gradient-projection variant, the norm-weighted L1 penalty and an L1 coefficient sweep for the unit-norm arm are unrun.
- Label: unrun
- Evidence: PROTOCOL.md#unrun, FINDINGS.md#unrun
- Display values: 6, 1
