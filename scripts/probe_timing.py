"""Times a short training probe per arm to size the baseline. Writes nothing but stdout."""
import sys
import time

sys.path.insert(0, __file__.rsplit("/scripts/", 1)[0] + "/src")
import sae_synth as s

steps = int(sys.argv[1]) if len(sys.argv) > 1 else 300
for N in (10_000, 50_000):
    data = s.generate_data(16, 32, N, 3, 42)
    for kind in ("topk", "standard"):
        t0 = time.time()
        h = s.train(kind, data["X"], data["A"], steps, seeds=range(42, 47), log_interval=steps)
        dt = time.time() - t0
        print(f"N={N} kind={kind} steps={steps} seconds={dt:.2f} per_step_ms={1000*dt/steps:.2f} "
              f"gt_mcc_end={[round(v,3) for v in h[-1]['gt_mcc']]} pw={h[-1]['pw_mcc']:.3f}", flush=True)
