"""Development-slice baseline: one SAE type, 5 training seeds, data seed 42. Refuses to overwrite its outputs."""
import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
import sae_synth as s
from prt import integrity

p = argparse.ArgumentParser()
p.add_argument("--kind", choices=["topk", "standard"], required=True)
p.add_argument("--out", required=True)
p.add_argument("--n", type=int, default=8)
p.add_argument("--m", type=int, default=16)
p.add_argument("--N", type=int, default=5000)
p.add_argument("--steps", type=int, default=30000)
p.add_argument("--data-seed", type=int, default=42)
p.add_argument("--threads", type=int, default=1)
a = p.parse_args()
s.torch.set_num_threads(a.threads)

prog = integrity.open_new(a.out + ".progress.jsonl")
data = s.generate_data(a.n, a.m, a.N, 3, a.data_seed)
t0 = time.time()


def log(rec):
    prog.write(json.dumps({"kind": a.kind, "seconds": round(time.time() - t0, 1), **rec}) + "\n")
    prog.flush()


hist = s.train(a.kind, data["X"], data["A"], a.steps, seeds=range(42, 47), on_eval=log)
with integrity.open_new(a.out + ".json") as f:
    json.dump({"config": vars(a), "seconds": round(time.time() - t0, 1), "history": hist}, f)
print(json.dumps({"kind": a.kind, "final_gt_mcc": hist[-1]["gt_mcc"], "final_pw_mcc": hist[-1]["pw_mcc"]}))
