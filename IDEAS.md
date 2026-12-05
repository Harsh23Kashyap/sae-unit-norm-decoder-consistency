# Ideas

Written 2026-12-01 at quick depth. Each candidate fits the synthetic path on this CPU.

## Candidates

1. Unit-norm decoder for the Standard SAE (chosen). Project every decoder column to unit norm after each Adam step and compare with the released unconstrained Standard SAE on the same data draws and seeds. Tests whether the Standard SAE's low and falling consistency comes from the unconstrained penalty scale.
2. Sample-size dose response for TopK. Train TopK at 1,000, 2,000, 5,000 and 10,000 samples. Theorem 1 needs a witness set of supports in the data, and with 16 features and k = 3 there are 560 supports, so GT-MCC should fall once many supports have few samples. Costs about 4 TopK runs per data draw at 21 to 33 ms per step, which is more than the budget allows.
3. Misspecified k for TopK. Train with k = 2, 4 and 6 against a true k = 3. The round-trip condition in Section 4.1 assumes exact k-sparsity at the true k; under-specified k cannot reconstruct the data exactly. Same cost problem as candidate 2.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Paulo and Belrose (2025), cited in Section 2 for low run-to-run overlap between SAEs; from the citation alone I cannot tell whether it varies the decoder norm constraint. The paper itself has a "decoder norm" keyword hit on page 14, which I have not read, so a later stage has to read that page before any novelty statement.

## Chosen hypothesis

In the matched synthetic setting, the Standard SAE's L1 penalty loses force because decoder column norms grow without bound (development run: mean norm from 0.10 at step 0 to 1.20 at the GT-MCC peak, step 8,700, and 4.83 at step 30,000, while mean GT-MCC fell from 0.716 to 0.662). Constraining decoder columns to unit norm removes that freedom, so:

- Prediction: on fresh data draws, the constrained Standard SAE ends with higher GT-MCC than the unconstrained one (paired difference at least 0.05) and shows no late decline (final GT-MCC within 0.01 of its peak).
- Supported: the paired difference is at least 0.05 and its 95% interval excludes 0.
- Tie: the 95% interval lies inside plus or minus 0.03, so the penalty scale does not explain the gap.
- Opposite: the paired difference is at most minus 0.05, so the constraint hurts.
- Anything else is inconclusive. PROTOCOL.md holds the binding thresholds, including the sign floor of 5 of 6 draws.
- Mechanism check: in the unconstrained arm, the mean decoder norm at the final step exceeds the norm at the GT-MCC peak step, and the decline (peak minus final) is larger than in the constrained arm. If the constrained arm declines as much, the norm-growth explanation fails even if the means differ.
