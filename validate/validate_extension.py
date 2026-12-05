"""Independent validator for the sealed extension run (results/extension/run-1).

Written from the raw cell outputs, PROTOCOL.md and the released metric definition (utils.MCC in the
paper's Apache-2.0 repository: rows normalized, Hungarian matching on 1 minus cosine, mean matched
cosine). Imports nothing from src/ or scripts/. True dictionaries are regenerated with the released
draw order (generate_data.py: np.random.seed(seed), then randn(m, n) with unit-norm rows).

Usage: environment/.venv/bin/python validate/validate_extension.py [--out results/extension-validation.json]
"""
import argparse
import copy
import gzip
import hashlib
import itertools
import json
import os
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import t as student_t

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension/run-1"
COHORT = [1001, 1002, 1003, 1004, 1005, 1006]
DEV_SEEDS = [42]
ARMS = ["standard", "standard_unit_norm"]
TREATED, CONTROL = "standard_unit_norm", "standard"
SETTING = {"n": 8, "m": 16, "N": 5000, "k": 3, "steps": 30000, "train_seeds": [42, 43, 44, 45, 46],
           "lr": 1e-4, "l1_coeff": 1e-2, "log_interval": 100}
TARGET, MARGIN, FLOOR, MECH_GAP = 0.05, 0.03, 5, 0.01
METRIC_TOL = 1e-5
SUMMARY_TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def true_dictionary(seed, n=SETTING["n"], m=SETTING["m"]):
    np.random.seed(seed)
    a = np.random.randn(m, n)
    return a / np.linalg.norm(a, axis=1, keepdims=True)


def mcc(a, b, absolute=False):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    a = a / np.linalg.norm(a, axis=1, keepdims=True)
    b = b / np.linalg.norm(b, axis=1, keepdims=True)
    # numpy's Accelerate matmul on this Mac can raise spurious FP warnings; finiteness is checked instead.
    with np.errstate(all="ignore"):
        cos = a @ b.T
    if not np.isfinite(cos).all():
        raise ValueError("non-finite cosine matrix")
    if absolute:
        cos = np.abs(cos)
    r, c = linear_sum_assignment(1 - cos)
    return float(cos[r, c].mean())


def load_bundle(pkg=PKG):
    bundle = {"cells": {}, "receipts": {}}
    for d in COHORT:
        for arm in ARMS:
            name = f"{d}-{arm}"
            with open(os.path.join(pkg, RUN, name + ".json")) as f:
                bundle["cells"][name] = json.load(f)
            with gzip.open(os.path.join(pkg, RUN, name + ".receipt.json.gz")) as f:
                bundle["receipts"][name] = json.loads(f.read())
    for key, rel in (("summary", f"{RUN}/summary.json"), ("runner_record", "results/extension/run-1.runner-record.json"),
                     ("run_record", "results/extension-run.json"), ("freeze", "results/freeze.json")):
        with open(os.path.join(pkg, rel)) as f:
            bundle[key] = json.load(f)
    return bundle


def input_files():
    names = [f"{d}-{arm}{ext}" for d in COHORT for arm in ARMS for ext in (".json", ".receipt.json.gz")]
    rels = [f"{RUN}/{n}" for n in names] + [f"{RUN}/summary.json", "results/extension/run-1.runner-record.json",
                                             "results/extension-run.json", "results/freeze.json", "PROTOCOL.md"]
    return {r: sha256(os.path.join(PKG, r)) for r in rels}


def recompute_cell(hist):
    mean = lambda rec, key: float(np.mean(rec[key]))
    curve = [mean(h, "gt_mcc") for h in hist]
    i = int(np.argmax(curve))
    last = hist[-1]
    return {"final_gt_mcc": curve[-1], "peak_gt_mcc": curve[i], "peak_step": hist[i]["step"],
            "decline": curve[i] - curve[-1], "final_pw_mcc": float(last["pw_mcc"]),
            "final_gt_mcc_abs": mean(last, "gt_mcc_abs"), "norm_final": mean(last, "dec_norm_mean"),
            "norm_at_peak": mean(hist[i], "dec_norm_mean"), "final_l0": mean(last, "l0"),
            "final_rec_loss": mean(last, "rec_loss")}


def decide(treated, control):
    diffs = np.array([t["final_gt_mcc"] - c["final_gt_mcc"] for t, c in zip(treated, control)])
    n = len(diffs)
    m = float(diffs.mean())
    half = float(student_t.ppf(0.975, n - 1) * diffs.std(ddof=1) / np.sqrt(n))
    lo, hi = m - half, m + half
    pos, neg = int((diffs > 0).sum()), int((diffs < 0).sum())
    if m >= TARGET and lo > 0 and pos >= FLOOR:
        verdict = "supported"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie"
    elif m <= -TARGET and hi < 0 and neg >= FLOOR:
        verdict = "opposite"
    else:
        verdict = "inconclusive"
    norm_gap = float(np.mean([c["norm_final"] for c in control]) - np.mean([c["norm_at_peak"] for c in control]))
    decline_gap = float(np.mean([c["decline"] for c in control]) - np.mean([t["decline"] for t in treated]))
    return {"n_data_draws": n, "differences": diffs.tolist(), "mean_difference": m, "ci95": [lo, hi],
            "positive": pos, "negative": neg, "verdict": verdict,
            "mechanism": {"control_norm_final_minus_peak": norm_gap, "decline_control_minus_treated": decline_gap,
                          "consistent": bool(norm_gap > 0 and decline_gap > MECH_GAP)}}


def close(a, b, tol):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(close(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(a, str) or a is None:
        return a == b
    return isinstance(b, (int, float)) and not isinstance(b, bool) and abs(a - b) <= tol


def validate(b, pkg=PKG):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    bad = [f for f, h in b["freeze"]["files"].items() if sha256(os.path.join(pkg, f)) != h]
    check("sealed files unchanged since the seal (sha256 against results/freeze.json)", not bad,
          f"{len(b['freeze']['files']) - len(bad)} of {len(b['freeze']['files'])} match" + (f"; differ: {bad}" if bad else ""))

    seeds = sorted({c["data_seed"] for c in b["cells"].values()})
    expected = {f"{d}-{a}" for d in COHORT for a in ARMS}
    members_ok = (set(b["cells"]) == expected and set(b["receipts"]) == expected and b["summary"]["cohort"] == COHORT
                  and b["summary"]["complete_data_draws"] == COHORT and set(b["summary"]["cells"]) == expected)
    check("membership: 12 cells, cohort 1001 to 1006, both arms per draw", members_ok and seeds == COHORT,
          f"{len(b['cells'])} cells, data seeds {seeds}, summary cohort {b['summary']['cohort']}")
    check("split: no development seed among cohort draws", not set(seeds) & set(DEV_SEEDS)
          and not set(b["summary"]["cohort"]) & set(DEV_SEEDS), f"development seeds {DEV_SEEDS}")

    ident = [n for n, c in b["cells"].items() if f"{c['data_seed']}-{c['arm']}" != n or c["setting"] != SETTING]
    check("identity: each cell's data_seed, arm and setting match its file name and PROTOCOL.md", not ident,
          f"mismatched: {ident}" if ident else "12 of 12")

    grid = list(range(0, SETTING["steps"] + 1, SETTING["log_interval"]))
    shape = [n for n, c in b["cells"].items() if [h["step"] for h in c["history"]] != grid
             or any(len(h[k]) != 5 for h in c["history"] for k in ("gt_mcc", "gt_mcc_abs", "rec_loss", "l0", "dec_norm_mean"))
             or np.asarray(c["final_dictionaries"]).shape != (5, SETTING["m"], SETTING["n"])
             or not np.isfinite(np.asarray(c["final_dictionaries"])).all()]
    check("counts: 301 evaluations (steps 0 to 30,000 by 100), 5 seeds, 5 dictionaries of 16 by 8 per cell", not shape,
          f"bad cells: {shape}" if shape else "12 of 12")
    if shape or ident or not members_ok:
        return checks

    worst = {"gt_mcc": 0.0, "gt_mcc_abs": 0.0, "pw_mcc": 0.0, "dec_norm_mean": 0.0}
    label, from_dicts = [], {}
    for name, c in b["cells"].items():
        a_true = true_dictionary(c["data_seed"])
        dicts = [np.asarray(x, dtype=np.float64) for x in c["final_dictionaries"]]
        last = c["history"][-1]
        gt = [mcc(a_true, d) for d in dicts]
        from_dicts[name] = float(np.mean(gt))
        gt_abs = [mcc(a_true, d, absolute=True) for d in dicts]
        pw = float(np.mean([mcc(dicts[i], dicts[j]) for i, j in itertools.combinations(range(5), 2)]))
        norms = [float(np.linalg.norm(d, axis=1).mean()) for d in dicts]
        worst["gt_mcc"] = max(worst["gt_mcc"], max(abs(x - y) for x, y in zip(gt, last["gt_mcc"])))
        worst["gt_mcc_abs"] = max(worst["gt_mcc_abs"], max(abs(x - y) for x, y in zip(gt_abs, last["gt_mcc_abs"])))
        worst["pw_mcc"] = max(worst["pw_mcc"], abs(pw - last["pw_mcc"]))
        worst["dec_norm_mean"] = max(worst["dec_norm_mean"], max(abs(x - y) for x, y in zip(norms, last["dec_norm_mean"])))
        unit = all(abs(x - 1) < 1e-5 for x in norms)
        if unit != (c["arm"] == TREATED):
            label.append(name)
    for key, val in worst.items():
        check(f"final {key} recomputed from final dictionaries matches the logged value per seed (tol {METRIC_TOL})",
              val <= METRIC_TOL, f"max abs difference {val:.3g} over 60 seeds")
    check("label: treated cells have unit-norm decoder rows and control cells do not", not label,
          f"inconsistent: {label}" if label else "12 of 12")

    recomputed = {n: recompute_cell(c["history"]) for n, c in b["cells"].items()}
    off = [n for n in expected if not close(recomputed[n], b["summary"]["cells"].get(n), SUMMARY_TOL)]
    check(f"summary cell fields (10 per cell) recomputed from history (tol {SUMMARY_TOL})", not off,
          f"differ: {sorted(off)}" if off else "120 of 120 fields")

    dec = decide([recomputed[f"{d}-{TREATED}"] for d in COHORT], [recomputed[f"{d}-{CONTROL}"] for d in COHORT])
    check("decision recomputed (D_d, mean, 95% t interval, sign counts, verdict, mechanism) matches summary.json",
          close(dec, b["summary"]["decision"], SUMMARY_TOL),
          f"mean D {dec['mean_difference']:.4f}, ci95 [{dec['ci95'][0]:.4f}, {dec['ci95'][1]:.4f}], "
          f"{dec['positive']} positive and {dec['negative']} negative of {dec['n_data_draws']}, verdict {dec['verdict']}")

    d_dicts = [from_dicts[f"{d}-{TREATED}"] - from_dicts[f"{d}-{CONTROL}"] for d in COHORT]
    endpoint_dicts = float(np.mean(d_dicts))
    check("primary endpoint recomputed from final dictionaries and regenerated true dictionaries matches summary.json",
          close(d_dicts, b["summary"]["decision"]["differences"], METRIC_TOL)
          and abs(endpoint_dicts - b["summary"]["decision"]["mean_difference"]) <= METRIC_TOL,
          f"mean D {endpoint_dicts:.6f} against {b['summary']['decision']['mean_difference']:.6f}")

    pr = b["run_record"]["primary_result"]
    check("results/extension-run.json primary result matches the recomputed decision",
          close([pr["mean_difference"], pr["ci95"], pr["positive_draws"], pr["negative_draws"], pr["n_data_draws"],
                 pr["verdict"], pr["mechanism_consistent"], pr["target_met"]],
                [dec["mean_difference"], dec["ci95"], dec["positive"], dec["negative"], dec["n_data_draws"],
                 dec["verdict"], dec["mechanism"]["consistent"], dec["mean_difference"] >= TARGET], SUMMARY_TOL),
          f"verdict {pr['verdict']}, target_met {pr['target_met']}")

    rec_bad = [n for n, r in b["receipts"].items() if r["returncode"] != 0 or r["timed_out"] or r["stderr"]
               or r["cmd"][-4:-1] != ["--cell", n.split("-", 1)[0], n.split("-", 1)[1]]
               or os.path.basename(r["cmd"][-1]) != n]
    rr = b["runner_record"]
    missing = [o for o in rr["outputs"] if not os.path.exists(os.path.join(pkg, o))]
    check("receipts: 12, each exit 0, not timed out, empty stderr, command names its own cell", not rec_bad
          and len(b["receipts"]) == 12, f"bad: {rec_bad}" if rec_bad else "12 of 12")
    check("runner record: exit 0, no failed cells, every listed output exists",
          rr["exit_code"] == 0 and rr["failed_cells"] == [] and not missing,
          f"{len(rr['outputs']) - len(missing)} of {len(rr['outputs'])} outputs exist")
    validate.recomputed = {"primary_endpoint": dec["mean_difference"], "primary_endpoint_from_dictionaries": endpoint_dicts,
                           "ci95": dec["ci95"], "positive_draws": dec["positive"],
                           "negative_draws": dec["negative"], "verdict": dec["verdict"], "differences": dec["differences"],
                           "mechanism": dec["mechanism"],
                           "final_gt_mcc": {n: recomputed[n]["final_gt_mcc"] for n in sorted(recomputed)},
                           "max_abs_metric_difference": worst}
    return checks


def corruptions():
    def swap_summary(b):
        s = b["summary"]["cells"]
        s["1001-standard"]["final_gt_mcc"], s["1002-standard"]["final_gt_mcc"] = (s["1002-standard"]["final_gt_mcc"],
                                                                                    s["1001-standard"]["final_gt_mcc"])

    def reorder_diffs(b):
        d = b["summary"]["decision"]["differences"]
        d[0], d[5] = d[5], d[0]

    def swap_dicts(b):
        c = b["cells"]
        c["1001-standard"]["final_dictionaries"], c["1002-standard"]["final_dictionaries"] = (
            c["1002-standard"]["final_dictionaries"], c["1001-standard"]["final_dictionaries"])

    def bump_summary(b):
        b["summary"]["cells"]["1004-standard_unit_norm"]["final_gt_mcc"] += 0.01

    def bump_history(b):
        b["cells"]["1003-standard"]["history"][-1]["gt_mcc"][2] += 0.001

    def perturb_dict(b):
        row = b["cells"]["1005-standard_unit_norm"]["final_dictionaries"][0][3]
        row[:] = [-x for x in row]

    def drop_draw(b):
        for arm in ARMS:
            del b["cells"][f"1006-{arm}"]
            del b["summary"]["cells"][f"1006-{arm}"]
        b["summary"]["cohort"] = COHORT[:5]
        b["summary"]["complete_data_draws"] = COHORT[:5]

    def dev_seed_in(b):
        for arm in ARMS:
            b["cells"][f"1006-{arm}"]["data_seed"] = 42

    def flip_arms(b):
        c = b["cells"]
        c["1003-standard"], c["1003-standard_unit_norm"] = c["1003-standard_unit_norm"], c["1003-standard"]
        c["1003-standard"]["arm"], c["1003-standard_unit_norm"]["arm"] = "standard", "standard_unit_norm"

    def flip_verdict(b):
        b["summary"]["decision"]["verdict"] = "inconclusive"

    return [("reorder: swap final GT-MCC of two cells in summary.json", swap_summary),
            ("reorder: swap two draws in the decision's difference list", reorder_diffs),
            ("reorder: swap the final dictionaries of two draws", swap_dicts),
            ("score change: +0.01 on one cell's summary final GT-MCC", bump_summary),
            ("score change: +0.001 on one seed's logged final GT-MCC", bump_history),
            ("score change: negate one learned dictionary row", perturb_dict),
            ("membership change: drop data draw 1006", drop_draw),
            ("membership change: relabel draw 1006 as development seed 42", dev_seed_in),
            ("label flip: swap the arm labels of draw 1003", flip_arms),
            ("label flip: verdict tie changed to inconclusive", flip_verdict)]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results/extension-validation.json")
    a = p.parse_args(argv)
    clean = load_bundle()
    checks = validate(copy.deepcopy(clean))
    recomputed = validate.recomputed
    tests = []
    for name, corrupt in corruptions():
        b = copy.deepcopy(clean)
        corrupt(b)
        failed = [c["name"] for c in validate(b) if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    passed = all(c["ok"] for c in checks)
    out = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "command": "environment/.venv/bin/python validate/validate_extension.py", "inputs": input_files(),
           "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
           "scope": "Recomputes the analysis from saved outputs; does not retrain models."}
    with open(os.path.join(PKG, a.out), "w") as f:
        json.dump(out, f, indent=1)
    print(f"passed={passed} checks_ok={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions_rejected={sum(t['rejected'] for t in tests)}/{len(tests)}")
    for c in checks:
        print(("ok   " if c["ok"] else "FAIL ") + c["name"] + " :: " + c["detail"])
    for t in tests:
        print(("rejected " if t["rejected"] else "MISSED   ") + t["name"])
    return 0 if passed and all(t["rejected"] for t in tests) else 1


if __name__ == "__main__":
    sys.exit(main())
