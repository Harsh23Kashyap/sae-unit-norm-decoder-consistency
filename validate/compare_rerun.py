"""Compare the clean rerun (results/extension/rerun-1) with the first run by PROTOCOL.md's rerun rule.

Rule: for every cell, final GT-MCC within 1e-6 of the first run, and the same verdict. Everything else
is reported as a difference size and does not change `matched`. Imports nothing from src/ or scripts/.

Usage: python3 validate/compare_rerun.py
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST, RERUN = "results/extension/run-1", "results/extension/rerun-1"
COHORT = [1001, 1002, 1003, 1004, 1005, 1006]
ARMS = ["standard", "standard_unit_norm"]
TOL = 1e-6
TIMING = {"seconds"}


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def sha256(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def max_diff(a, b, path=""):
    """Largest absolute numeric difference and the list of non-numeric mismatches, skipping timing keys."""
    if isinstance(a, dict):
        if a.keys() != b.keys():
            return 0.0, [f"{path}: keys differ"]
        out = (0.0, [])
        for k in a:
            if k in TIMING:
                continue
            d, m = max_diff(a[k], b[k], f"{path}.{k}")
            out = (max(out[0], d), out[1] + m)
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return 0.0, [f"{path}: length {len(a)} against {len(b)}"]
        out = (0.0, [])
        for i, (x, y) in enumerate(zip(a, b)):
            d, m = max_diff(x, y, f"{path}[{i}]")
            out = (max(out[0], d), out[1] + m)
        return out
    if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)) and not isinstance(b, bool):
        return abs(a - b), []
    return 0.0, ([] if a == b else [f"{path}: {a!r} against {b!r}"])


def main():
    first, rerun = load(f"{FIRST}/summary.json"), load(f"{RERUN}/summary.json")
    differences, per_cell = [], {}
    for d in COHORT:
        for arm in ARMS:
            name = f"{d}-{arm}"
            a, b = first["cells"][name]["final_gt_mcc"], rerun["cells"][name]["final_gt_mcc"]
            per_cell[name] = abs(a - b)
            if abs(a - b) > TOL:
                differences.append(f"cells.{name}.final_gt_mcc: {a!r} against {b!r}")
    if first["decision"]["verdict"] != rerun["decision"]["verdict"]:
        differences.append(f"decision.verdict: {first['decision']['verdict']} against {rerun['decision']['verdict']}")

    summary_diff, summary_other = max_diff(first, rerun)
    cell_diff, cell_other = 0.0, []
    receipts_bad = []
    for d in COHORT:
        for arm in ARMS:
            name = f"{d}-{arm}"
            x, o = max_diff(load(f"{FIRST}/{name}.json"), load(f"{RERUN}/{name}.json"), name)
            cell_diff, cell_other = max(cell_diff, x), cell_other + o
            with gzip.open(os.path.join(PKG, RERUN, name + ".receipt.json.gz")) as f:
                r = json.loads(f.read())
            if r["returncode"] != 0 or r["timed_out"] or r["stderr"]:
                receipts_bad.append(name)

    log = open(os.path.join(PKG, "results/extension/rerun-1.heavy.log")).read()
    times = {k: open(os.path.join(PKG, f"results/extension/rerun-1.{k}")).read().strip() for k in ("started", "finished")}
    validation = load("results/extension-validation.json")
    record_unchanged = sha256("results/extension-run.json") == validation["inputs"]["results/extension-run.json"]
    no_cache_dirs = not any(os.path.exists(os.path.join(PKG, f"results/extension/rerun-1.{k}")) for k in ("no-pycache", "no-cache"))
    matched = not differences

    out = {
        "label": "clean rerun",
        "environment": ("the locked uv environment from stage 5 (environment/.venv, Python 3.11.15, torch 2.6.0, from "
                        "environment/uv.lock), not rebuilt; env -i with only HOME, PATH and LANG plus "
                        "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX and XDG_CACHE_HOME pointed at paths that did "
                        "not exist, so no bytecode cache was read or written and no user cache was used"),
        "commands": [
            "cd ../../toolkit && env -i HOME=\"$HOME\" PATH=/opt/homebrew/bin:/usr/bin:/bin LANG=en_US.UTF-8 "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=../projects/study-083/results/extension/rerun-1.no-pycache "
            "XDG_CACHE_HOME=../projects/study-083/results/extension/rerun-1.no-cache python3 -m prt heavy -- "
            "../projects/study-083/environment/.venv/bin/python ../projects/study-083/scripts/run_extension.py "
            "--out-dir ../projects/study-083/results/extension/rerun-1",
            "python3 validate/compare_rerun.py"],
        "cwd": "package folder",
        "started": times["started"], "finished": times["finished"],
        "methods_rerun": "both arms (standard_unit_norm and the control, standard) on all 6 cohort draws, 12 cells, 5 training seeds each",
        "compared": ["cells.<draw>-<arm>.final_gt_mcc for 12 cells (summary.json)", "decision.verdict"],
        "excluded_fields": ["seconds in cell JSON files, receipts and progress JSONL (timings)",
                            "receipt cmd and stdout (output paths name the run directory)"],
        "tolerances": {"cells.*.final_gt_mcc": TOL, "decision.verdict": "exact"},
        "matched": matched,
        "differences": differences,
        "verdicts": {"first": first["decision"]["verdict"], "rerun": rerun["decision"]["verdict"]},
        "max_abs_difference": {"final_gt_mcc_per_cell": max(per_cell.values()), "summary_json_all_numeric": summary_diff,
                               "cell_json_all_numeric_including_history_and_final_dictionaries": cell_diff},
        "non_numeric_mismatches": summary_other + cell_other,
        "rerun_receipts_ok": f"{12 - len(receipts_bad)} of 12" + (f"; bad: {receipts_bad}" if receipts_bad else ""),
        "expected_stop": ("the runner stopped with FileExistsError on results/extension-run.json after writing summary.json"
                          if "FileExistsError" in log else "no FileExistsError in the wrapper log"),
        "first_run_record_unchanged": record_unchanged,
        "cache_paths_never_created": no_cache_dirs,
        "wrapper_log": "results/extension/rerun-1.heavy.log",
    }
    with open(os.path.join(PKG, "results/rerun.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("matched", "differences", "verdicts", "max_abs_difference", "rerun_receipts_ok",
                                          "expected_stop", "first_run_record_unchanged", "cache_paths_never_created")}, indent=1))
    return 0 if matched else 1


if __name__ == "__main__":
    sys.exit(main())
