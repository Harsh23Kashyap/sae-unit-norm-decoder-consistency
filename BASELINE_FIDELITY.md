# Baseline fidelity

Written on 2026-12-01 before the baseline ran. The Verdict section was added after the run.

## Reported

- Source: Section 4.2 and Figures 1 and 2 on page 5 of the ACL 2026 paper (2026.acl-long.99).
- Setting in the text: observed dimension m = 8, d_gt = 16 ground-truth features, k = 3 active features per sample, n = 50,000 samples, matched regime (d_sae = d_gt, TopK k = 3), 5 training seeds per SAE type.
- Figure 1: final GT-MCC 0.97 for the TopK SAE and 0.63 for the Standard (ReLU with L1) SAE, with error bars over seeds.
- Figure 2: PW-MCC follows GT-MCC over 300 evaluation steps; the Standard SAE peaks at 0.72 and ends at 0.63; the TopK SAE rises steadily.
- The authors release training notebooks with no saved outputs, logs or checkpoints, so there is nothing to replay. This baseline is a small fresh run.

## Ours

- Code: my reimplementation in src/sae_synth.py of the released generator, models, MCC and training loop (commit 32da471c, Apache-2.0). It keeps the release's initialization order, full-batch Adam at lr 1e-4, 30,000 steps, l1_coeff 1e-2 on both SAE types, no decoder normalization during training, evaluation every 100 steps and seeds 42 to 46.
- Dimensions: the paper's stated 8 and 16, not the released notebooks' 16 and 32. A timing probe (300 steps, 5 models, 16 and 32 dimensions, 50,000 points) took 375 ms per step for TopK and 243 ms per step for Standard, so the released scale would need about 3.1 hours for TopK alone; it is unrun.
- Development slice: data seed 42 (the released seed), first 5,000 samples instead of 50,000. One data draw, 5 training seeds per arm.
- Code values are |N(0, 1)| as in the released generator, not the signed Gaussians the text describes.
- GT-MCC and PW-MCC use the released signed cosine matching. The paper's absolute-value form is also logged.

## Tolerance

Stated before the run. The baseline is within tolerance when all four hold at the final step:

1. Ordering: mean GT-MCC of TopK above mean GT-MCC of Standard.
2. TopK mean GT-MCC at least 0.90 (reported 0.97; 0.07 allowed for 5,000 samples).
3. Gap (TopK minus Standard, mean GT-MCC) at least 0.15 (reported 0.34).
4. PW-MCC ordering matches the GT-MCC ordering.

If 1 holds and 2 or 3 misses, the verdict is "ordering reproduced, size not reproduced at this scale". If 1 fails, the baseline fails and the extension design changes before the seal.

## Verdict

Filled after attempt 2 finished (actual local execution, development slice only). Attempt 1 was stopped for speed and is kept in results/baseline/attempt-1-aborted/ with a note.

| Final step 30,000, 5 seeds | TopK | Standard | Reported |
|---|---|---|---|
| Mean GT-MCC | 0.886 (0.848 to 0.913, SD 0.027) | 0.662 (0.602 to 0.694, SD 0.035) | 0.97 and 0.63 |
| Mean PW-MCC | 0.873 | 0.686 | follows GT-MCC |
| Peak GT-MCC (step) | 0.887 (29,600) | 0.716 (8,700) | Standard peak 0.72 |
| GT-MCC with absolute cosine | 0.903 | 0.711 | |
| Mean decoder column norm | 3.83 (from 1.00) | 4.83 (from 0.10) | not reported |
| Mean L0 | 3.00 | 7.97 | |
| Wall time | 440 s | 207 s | |

Checks against the tolerance:

1. Ordering: TopK 0.886 above Standard 0.662. Pass; every TopK seed (lowest 0.848) is above every Standard seed (highest 0.694).
2. TopK at least 0.90: fail, 0.886. TopK was still rising at step 30,000.
3. Gap at least 0.15: pass, 0.224 against a reported 0.34.
4. PW-MCC ordering: pass, 0.873 against 0.686.

Verdict: ordering reproduced, size not reproduced at this scale. The Standard SAE's curve matches the reported shape (peak 0.716 against 0.72, final 0.662 against 0.63). TopK ends 0.084 below the reported 0.97 with one tenth of the samples. The design goes ahead, because the extension compares two Standard arms and the Standard baseline is close to the paper.

Receipts: results/receipts/baseline-topk.json.gz (exit 0, 444.6 s) and results/receipts/baseline-standard.json.gz (exit 0, 211.8 s). src/sae_synth.py gained a return_model option after these runs started; a 300-step replay with the sealed code gave identical GT-MCC and PW-MCC at step 300 for both arms (difference 0.0).

Discriminating power (one calculation on this slice): the ordering is resolved at 5 seeds, since the two arms' seed ranges do not overlap. For the primary endpoint, the Standard arm's seed SD of 0.035 gives a paired SD of 0.022 between two 5-seed means; doubled for spread across draws (0.044), 6 draws give a 95% half-width of 0.046, under the 0.05 MDE, while 5 draws give 0.055. The cohort is therefore 6 draws, and no design change was needed.
