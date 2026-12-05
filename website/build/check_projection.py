"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")
ARMS = {"control": "standard", "unit_norm": "standard_unit_norm"}


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    summary = json.load(open(os.path.join(RUN, "summary.json")))
    problems = []
    if set(data) != {"schema", "package_version", "claims", "verdict", "cases", "data_sha256"}:
        problems.append(f"unexpected top-level fields {sorted(data)}")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    if data["verdict"] != summary["decision"]["verdict"]:
        problems.append("verdict differs from summary.json")
    if [c["data_seed"] for c in data["cases"]] != summary["cohort"]:
        problems.append("case seeds differ from the cohort")
    for i, case in enumerate(data["cases"]):
        seed = case["data_seed"]
        if case["change"] != f"{summary['decision']['differences'][i]:+.3f}":
            problems.append(f"draw {seed}: change differs from summary.json")
        if case["change"] not in claims["C2"]["display_values"]:
            problems.append(f"draw {seed}: change is not a C2 display value")
        for key, arm in ARMS.items():
            cell = json.load(open(os.path.join(RUN, f"{seed}-{arm}.json")))
            if case["steps"] != [row["step"] for row in cell["history"]]:
                problems.append(f"draw {seed}: steps differ from {arm}")
            if case[key] != [round(statistics.fmean(row["gt_mcc"]), 4) for row in cell["history"]]:
                problems.append(f"draw {seed}: {key} series differs from {arm}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
