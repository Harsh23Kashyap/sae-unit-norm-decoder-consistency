# Substance

## What an expert learns

In the paper's matched synthetic setting at one tenth of its sample count, holding the Standard SAE's decoder columns at unit norm changed final GT-MCC by -0.009 on average over 6 data draws (95% interval -0.028 to +0.009) and left the late decline in place (0.042 against 0.043 in the control), so unconstrained norm growth does not explain the Standard SAE's lower consistency there.

## Strongest objection

The unit-norm arm kept the release's L1 coefficient of 1e-2, and with columns held at norm 1 that coefficient is a different effective penalty: final reconstruction loss rose from 0.0005 to 0.0033 and L0 fell from 8.05 to 7.02, still above the 3 true active features. A tie at one coefficient does not rule out a gain at a coefficient chosen for the constrained model. The runs also used 5,000 samples, not the released 50,000, and the TopK comparison point comes from one development draw.

## Auditor verdict

Accept (auditor, 2 Dec 2026). The protocol was sealed before the run, and the 18 claims trace to saved results: 35 of 35 evidence references resolve, and the recomputed arm means match every rounded number. A separately written validator passed 16 of 16 checks, and a clean rerun matched exactly. The result is a tie, not a gain, and it holds only at 5,000 samples with the release's L1 coefficient, as the objection above says. That is a real answer to the question asked, not a thin package.
