"""Write public/data.json from validated results only. Fails if a validation did not pass, an input hash changed or the rerun did not match."""
import hashlib
import json
import os
import statistics

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")
ARMS = {"control": "standard", "unit_norm": "standard_unit_norm"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def mean_series(cell):
    return [round(statistics.fmean(row["gt_mcc"]), 4) for row in cell["history"]]


def build_cases(summary, c2_values):
    cases = []
    for i, seed in enumerate(summary["cohort"]):
        series, steps = {}, None
        for key, arm in ARMS.items():
            cell = json.load(open(os.path.join(RUN, f"{seed}-{arm}.json")))
            exact = [statistics.fmean(row["gt_mcc"]) for row in cell["history"]]
            logged = summary["cells"][f"{seed}-{arm}"]
            # The chart must show the same final value and peak the decision used.
            assert abs(exact[-1] - logged["final_gt_mcc"]) < 1e-9, f"{seed}-{arm} final differs"
            assert abs(max(exact) - logged["peak_gt_mcc"]) < 1e-9, f"{seed}-{arm} peak differs"
            assert cell["history"][exact.index(max(exact))]["step"] == logged["peak_step"], f"{seed}-{arm} peak step differs"
            these = [row["step"] for row in cell["history"]]
            assert steps is None or steps == these
            steps = these
            series[key] = mean_series(cell)
        change = f"{summary['decision']['differences'][i]:+.3f}"
        assert change == c2_values[3 + i], f"draw {seed}: {change} is not claim C2's {c2_values[3 + i]}"
        cases.append({"data_seed": seed, "change": change, "steps": steps, **series})
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert load("results/rerun.json")["matched"] is True, "clean rerun did not match"
    claims = load("claims.json")["claims"]
    c2 = next(c for c in claims if c["id"] == "C2")["display_values"]
    summary = load("results/extension/run-1/summary.json")
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "verdict": summary["decision"]["verdict"],
        "cases": build_cases(summary, c2),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), data["data_sha256"][:12])


if __name__ == "__main__":
    main()
