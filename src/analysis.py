"""Primary endpoint, interval and decision rule fixed in PROTOCOL.md."""
import math

import numpy as np
from scipy import stats

MDE = 0.05
TIE_MARGIN = 0.03
SIGN_FLOOR = 5


def cell_summary(history):
    """Per-arm numbers for one data draw: final and peak GT-MCC (mean over training seeds) and decoder norms."""
    gt = np.array([np.mean(r["gt_mcc"]) for r in history])
    norms = np.array([np.mean(r["dec_norm_mean"]) for r in history])
    peak = int(np.argmax(gt))
    return {
        "final_gt_mcc": float(gt[-1]), "peak_gt_mcc": float(gt[peak]), "peak_step": history[peak]["step"],
        "decline": float(gt[peak] - gt[-1]), "final_pw_mcc": float(history[-1]["pw_mcc"]),
        "final_gt_mcc_abs": float(np.mean(history[-1]["gt_mcc_abs"])),
        "norm_final": float(norms[-1]), "norm_at_peak": float(norms[peak]),
        "final_l0": float(np.mean(history[-1]["l0"])), "final_rec_loss": float(np.mean(history[-1]["rec_loss"])),
    }


def decide(treated, control):
    """treated and control: per-data-draw cell summaries in the same order."""
    d = np.array([t["final_gt_mcc"] - c["final_gt_mcc"] for t, c in zip(treated, control)])
    n = len(d)
    mean = float(d.mean())
    half = float(stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / math.sqrt(n)) if n > 1 else float("inf")
    lo, hi = mean - half, mean + half
    positive = int((d > 0).sum())
    negative = int((d < 0).sum())
    if mean >= MDE and lo > 0 and positive >= SIGN_FLOOR:
        verdict = "supported"
    elif -TIE_MARGIN <= lo and hi <= TIE_MARGIN:
        verdict = "tie"
    elif mean <= -MDE and hi < 0 and negative >= SIGN_FLOOR:
        verdict = "opposite"
    else:
        verdict = "inconclusive"
    norm_growth = float(np.mean([c["norm_final"] - c["norm_at_peak"] for c in control]))
    decline_gap = float(np.mean([c["decline"] for c in control]) - np.mean([t["decline"] for t in treated]))
    return {
        "n_data_draws": n, "differences": d.tolist(), "mean_difference": mean, "ci95": [lo, hi],
        "positive": positive, "negative": negative, "verdict": verdict,
        "mechanism": {"control_norm_final_minus_peak": norm_growth, "decline_control_minus_treated": decline_gap,
                      "consistent": bool(norm_growth > 0 and decline_gap > 0.01)},
    }
