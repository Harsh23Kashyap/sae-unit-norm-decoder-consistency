"""Sealed extension runner: unconstrained against unit-norm-decoder Standard SAE on the evaluation cohort.

Checks the seal before anything runs and never writes into an existing run directory. One gzip
receipt per (data draw, arm) cell; progress in JSONL; summary and results/extension-run.json at the end.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity

COHORT = [1001, 1002, 1003, 1004, 1005, 1006]
ARMS = {"standard": False, "standard_unit_norm": True}
SETTING = {"n": 8, "m": 16, "N": 5000, "k": 3, "steps": 30000, "train_seeds": [42, 43, 44, 45, 46],
           "lr": 1e-4, "l1_coeff": 1e-2, "log_interval": 100}
CELL_TIMEOUT = 3600


def seal_problems(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal at results/freeze.json"]
    return integrity.check_seal(pkg)


def run_cell(data_seed, arm, out_prefix):
    import torch
    import sae_synth as s
    torch.set_num_threads(1)
    data = s.generate_data(SETTING["n"], SETTING["m"], SETTING["N"], SETTING["k"], data_seed)
    prog = integrity.open_new(out_prefix + ".progress.jsonl")
    t0 = time.time()

    def log(rec):
        prog.write(json.dumps({"data_seed": data_seed, "arm": arm, "seconds": round(time.time() - t0, 1), **rec}) + "\n")
        prog.flush()

    hist, model = s.train("standard", data["X"], data["A"], SETTING["steps"], seeds=SETTING["train_seeds"], lr=SETTING["lr"],
                          l1_coeff=SETTING["l1_coeff"], log_interval=SETTING["log_interval"],
                          unit_norm_decoder=ARMS[arm], on_eval=log, return_model=True)
    with integrity.open_new(out_prefix + ".json") as f:
        json.dump({"data_seed": data_seed, "arm": arm, "setting": SETTING, "seconds": round(time.time() - t0, 1),
                   "history": hist, "final_dictionaries": [D.tolist() for D in model.dictionaries()]}, f)
    prog.close()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", default=os.path.join(PKG, "results", "extension", "run-1"))
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--cell", nargs=3, metavar=("DATA_SEED", "ARM", "OUT_PREFIX"))
    a = p.parse_args(argv)

    problems = seal_problems()
    if problems:
        print("refusing to run, seal check failed:", problems, file=sys.stderr)
        return 2
    if a.cell:
        run_cell(int(a.cell[0]), a.cell[1], a.cell[2])
        return 0

    os.makedirs(a.out_dir, exist_ok=False)
    cells = [(d, arm) for d in COHORT for arm in ARMS]
    progress = os.path.join(a.out_dir, "progress.jsonl")

    def one(cell):
        d, arm = cell
        prefix = os.path.join(a.out_dir, f"{d}-{arm}")
        r = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--cell", str(d), arm, prefix],
                                       prefix + ".receipt.json.gz", timeout=CELL_TIMEOUT)
        integrity.append_progress(progress, {"data_seed": d, "arm": arm, "returncode": r["returncode"],
                                             "timed_out": r["timed_out"], "seconds": r["seconds"]})
        return cell, r["returncode"]

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        codes = dict(ex.map(one, cells))

    from analysis import cell_summary, decide
    summaries = {}
    for (d, arm), rc in codes.items():
        path = os.path.join(a.out_dir, f"{d}-{arm}.json")
        if rc == 0 and os.path.exists(path):
            summaries[(d, arm)] = cell_summary(json.load(open(path))["history"])
    complete = [d for d in COHORT if all((d, arm) in summaries for arm in ARMS)]
    result = {"cohort": COHORT, "complete_data_draws": complete,
              "cells": {f"{d}-{arm}": v for (d, arm), v in summaries.items()}}
    if len(complete) == len(COHORT):
        result["decision"] = decide([summaries[(d, "standard_unit_norm")] for d in complete],
                                    [summaries[(d, "standard")] for d in complete])
    else:
        result["decision"] = {"verdict": "inconclusive", "reason": f"{len(complete)} of {len(COHORT)} data draws complete"}
    with integrity.open_new(os.path.join(a.out_dir, "summary.json")) as f:
        json.dump(result, f, indent=1)
    failed = [f"{d}-{arm}" for (d, arm), rc in codes.items() if rc != 0]
    outputs = [os.path.relpath(os.path.join(a.out_dir, n), PKG) for n in sorted(os.listdir(a.out_dir))]
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0 if not failed else 1, "failed_cells": failed,
                   "failure_kept": bool(failed), "outputs": outputs}, f, indent=1)
    print(json.dumps(result["decision"]))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
