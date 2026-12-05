# Gap analysis

Paper: Song, Muhamed et al., "Mechanistic Interpretability Should Prioritize Feature Consistency in Sparse Autoencoders", ACL 2026 (2026.acl-long.99). Scope: the matched synthetic check in Section 4.2 (Figures 1 and 2). Written 2026-12-01 at quick depth.

## Demonstrated

- On synthetic data x = A_gt f with k = 3 active features per sample, a TopK SAE ends at GT-MCC 0.97 and a Standard SAE (ReLU encoder, L1 penalty) ends at 0.63, over 5 training seeds on one data draw (Figure 1). PW-MCC follows GT-MCC, and the Standard SAE peaks at 0.72 before it falls to 0.63 (Figure 2).
- Assumptions of that result, from the text and the released notebooks: noiseless data; nonnegative code values in the released generator; d_sae equal to d_gt; TopK k equal to the true k; full-batch Adam at lr 1e-4 for 30,000 steps; the same L1 coefficient (1e-2) on both SAE types; no decoder norm constraint during training, because the call to normalize_decoder is commented out in both notebooks.
- Section 4.1 gives the theory for TopK only: under the spark condition and a witness set of k-sparse codes in the data, two dictionaries that factor the data agree up to permutation and scaling.

## Reproducible here

- The synthetic path runs on this CPU. The development baseline uses the paper's stated dimensions (8 observed, 16 features) and 5,000 samples. A timing probe of the released 16 and 32 dimensions at 50,000 samples measured 375 ms per step for 5 TopK models, about 3.1 hours for 30,000 steps, so the released scale is unrun.
- The LLM-activation results (Pythia-160M, Gemma-2-2B) are not reproducible here: they need GPU training, and the paper reports that one PW-MCC computation at d_sae = 65,536 took a few hours.

## Weakness

- The Standard SAE in the synthetic notebooks has an L1 penalty and unconstrained decoder norms. That loss falls when decoder columns grow and codes shrink by the same factor, so the penalty measured in unit-norm terms weakens as training goes on. The decline from 0.72 to 0.63 in Figure 2 has the shape this predicts, but the paper's pages that I read do not test it.
- The repository's own LLM trainers handle this scale freedom: examples/dictionary_learning/trainers/standard.py says at line 14 "Decoder column norms are constrained to 1" for the Towards Monosemanticity scheme, and at line 241 the April-update scheme multiplies the L1 term by the decoder column norms. The synthetic Standard SAE does neither. The TopK versus Standard gap may therefore mix two causes: exact k-sparsity, and an unconstrained penalty scale.
- One data draw, 5 seeds, and error bars over training seeds only, so the spread across ground-truth dictionaries is not measured.
- Text and code differ: dimensions 8 and 16 in the text against 16 and 32 in the notebooks, signed Gaussian codes in the text against |N(0, 1)| in the code, and an absolute cosine in the MCC definition against the signed cosine in utils.MCC.

## Prior work

- Not searched (quick depth).
- In the reading, Paulo and Belrose (2025), cited in Section 2, report run-to-run feature overlap "sometimes as low as 30%" for SAEs trained on the same data. Hillar and Sommer (2015) supply the uniqueness result behind Theorem 1.
- A keyword search of the paper text finds "decoder norm" on page 14, an appendix page I did not read. Whether the paper or later work tests a norm-constrained Standard SAE in the synthetic setting is unknown at this depth.

## Outcomes

- Useful: on fresh data draws, a unit-norm decoder constraint moves the Standard SAE's final GT-MCC by at least 0.05 in either direction, paired by data draw, with the decoder-norm mechanism check pointing the same way. That says how much of the reported gap belongs to the penalty scale.
- Tie: the paired difference sits inside plus or minus 0.03. The constraint does not explain the gap, which supports the paper's reading that exact sparsity matters.
- Failure: the development baseline does not show TopK above Standard, or runs crash or time out. That is reported as a failed or inconclusive check, not as a finding.
