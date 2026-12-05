# Paper selection: Mona Diab (Carnegie Mellon University)

Checked 2026-12-01. This is a speed-first shortlist of 2 candidates. The first candidate that passes the feasibility gate is chosen.

## Gate

- CPU-only Apple laptop, free tools, no Docker, no paid API.
- Released code installable with pip or npm, no compile-from-source toolchain.
- Public or generated data under a research-use license.
- Primary experiment estimated at about 15 minutes per run, so one run plus its clean rerun fits in 30 minutes, at a scale where the reported effect should still show.

Substance scores are my judgment: scientific value (30), centrality to the professor (25), headroom (20), scale invariance (15), application and fit (10).

## Candidate 1: SimBA: Simplifying Benchmark Analysis Using Performance Matrices Alone

- Venue and year: Findings of EMNLP 2025, DOI 10.18653/v1/2025.findings-emnlp.711. arXiv 2510.17998 v1, 20 Oct 2025.
- Authors: Nishant Subramani and Alfredo Gomez (equal contribution), Mona Diab. The author block of the arXiv source lists all three at the Carnegie Mellon University Language Technologies Institute. Diab is the last author (3 of 3).
- Open access: https://arxiv.org/abs/2510.17998 (CC BY 4.0 on arXiv) and https://aclanthology.org/2025.findings-emnlp.711.pdf
- Code: https://github.com/nishantsubramani/simba at commit c6c09974fde908b43320ff9032c50ac7991ac1da (19 Mar 2026). The repository holds one file, README.md, which says "Code coming soon; check back ~ April 1st 2026". There is no LICENSE file and no code as of 2026-12-01.
- Data: performance matrices for the HELM core scenarios (17 datasets, 29 models), MMLU (58 datasets, 79 models) and BigBenchLite (74 datasets, 45 models), per the Experiments section. The matrices are not released, and the sections I read do not name the model lists or result versions. Data license: none, because nothing is released.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: fail, no released code and no license
  - data: fail, the matrices are not released, and a rebuild from public HELM, MMLU and BIG-bench results could not be checked against the 29, 79 and 45 model sets the paper used
  - compute fit: pass, matrix operations on matrices of at most 74 by 79
  - scale: pass
  - result: FAIL (artifact and data)
- Substance scores: scientific value 18/30, centrality 22/25, headroom 14/20, scale invariance 13/15, application and fit 8/10. Total 75/100.

## Candidate 2: Mechanistic Interpretability Should Prioritize Feature Consistency in Sparse Autoencoders

- Venue and year: ACL 2026, long papers, pages 2172 to 2210, DOI 10.18653/v1/2026.acl-long.99. The earlier version is arXiv 2505.20254 v1 (26 May 2025), titled "Position: Mechanistic Interpretability Should Prioritize Feature Consistency in SAEs".
- Authors: Xiangchen Song and Aashiq Muhamed (equal contribution), Yujia Zheng, Lingjing Kong, Zeyu Tang, Mona T. Diab, Virginia Smith, Kun Zhang. The ACL PDF lists all eight at Carnegie Mellon University; Zeyu Tang is also at Stanford University and Kun Zhang also at MBZUAI. Diab is author 6 of 8.
- Open access: https://aclanthology.org/2026.acl-long.99.pdf and https://arxiv.org/abs/2505.20254 (CC BY 4.0 on arXiv)
- Code: https://github.com/xiangchensong/sae-feature-consistency at commit 32da471c92ee628d28feac2a3e30973ada8b994f (10 Jun 2025). License: Apache License 2.0 (LICENSE file read). Appendix H says the LLM-activation training code builds on the dictionary_learning package, which it states is MIT licensed.
- Data for the reproduced result: synthetic, made by synthetic/generate_data.py (k-sparse codes on a random Gaussian dictionary). No external dataset. The LLM-activation results (Pythia-160M, Gemma-2-2B) are out of scope.
- Primary experiment: Section 4.2, the matched-capacity synthetic check behind Figures 1 and 2. Five TopK SAEs and five Standard SAEs are trained with different seeds on the same data and compared by ground-truth MCC (GT-MCC) and pairwise MCC (PW-MCC). Reported: final GT-MCC 0.97 for TopK and 0.63 for Standard; PW-MCC follows GT-MCC; Standard peaks at 0.72 and ends at 0.63.
- Compute estimate (arithmetic, not measured): each released notebook trains 5 models full-batch on 50,000 points of dimension 16 with a 32-wide dictionary for 30,000 steps. That is about 0.31 GFLOP per model step, about 46 TFLOP per SAE type and about 92 TFLOP for both types. At an assumed 20 to 50 GFLOP/s on this CPU, the full scale takes 31 to 77 minutes per run, which does not fit. With 10,000 points (one fifth) and every other setting kept, the estimate is 6 to 15 minutes per run. A timing probe of a few hundred steps has to confirm this before the protocol is fixed.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass, Apache-2.0 Python code; the synthetic path imports numpy, scipy, torch, einops, plotly, tqdm and IPython, all available as pip wheels; the notebooks use CUDA only when it is present and otherwise run on CPU
  - data: pass, generated locally
  - compute fit: pass at 10,000 points, from the estimate above
  - scale: pass with a condition: the TopK over Standard gap should still show at 10,000 points, but that is unrun
  - result: PASS
- Substance scores: scientific value 20/30, centrality 12/25, headroom 15/20, scale invariance 13/15, application and fit 6/10. Total 66/100.
- Caveats: Diab is a middle author. SAE interpretability is close to her responsible AI work but outside her multilingual and Arabic NLP work. The paper gives m = 8 and d_gt = 16 for this setting, while both released notebooks use activation_dim 16 and dict_size 32; this is an open question for the next stage.

## Chosen paper

Chosen paper: Mechanistic Interpretability Should Prioritize Feature Consistency in Sparse Autoencoders (ACL 2026; arXiv 2505.20254), primary experiment Section 4.2 (Figures 1 and 2).

Why it won: it is the first of the 2 candidates to pass the gate. SimBA scores higher on substance (75 against 66 out of 100) and is closer to Diab's own work, but no code or data has been released for it, so a local run could not be checked against the authors' artifacts. No further candidates were examined.
