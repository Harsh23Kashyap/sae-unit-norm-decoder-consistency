"""Accept an exported draw record only if every field matches the site's data file.

Usage: python3 website/tools/check_export.py <exported.json> [<data.json>]
The data file defaults to website/dist/data.json, then website/public/data.json.
"""
import hashlib
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULTS = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def check(record, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("the data file does not match its own data_sha256")
    if record.get("schema") != 1:
        problems.append("schema is not 1")
    if record.get("package_version") != data.get("package_version"):
        problems.append("package_version differs from the data file")
    if record.get("data_sha256") != data.get("data_sha256"):
        problems.append("data_sha256 differs from the data file")
    claims = {c["id"]: c for c in data.get("claims", [])}
    ids = record.get("claim_ids") or []
    if "C2" not in ids:
        problems.append("claim_ids lacks C2, the per-draw claim")
    problems += [f"claim {i} is not in the data file" for i in ids if i not in claims]
    try:
        datetime.fromisoformat(str(record.get("exported_at", "")).replace("Z", "+00:00"))
    except ValueError:
        problems.append("exported_at is not an ISO time")
    case = record.get("case") or {}
    match = next((c for c in data.get("cases", []) if c["data_seed"] == case.get("data_seed")), None)
    if match is None:
        problems.append(f"data seed {case.get('data_seed')} is not one of the saved draws")
    else:
        for key in ("change", "steps", "control", "unit_norm"):
            if case.get(key) != match[key]:
                problems.append(f"case {key} differs from the saved draw")
        if "C2" in claims and case.get("change") not in claims["C2"]["display_values"]:
            problems.append("case change is not a value of claim C2")
    if record.get("evidence_label") != claims.get("C2", {}).get("label"):
        problems.append("evidence_label differs from claim C2")
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        return 2
    data_path = sys.argv[2] if len(sys.argv) > 2 else next((p for p in DEFAULTS if os.path.exists(p)), None)
    if not data_path:
        print("FAIL no data file found")
        return 1
    record = json.load(open(sys.argv[1]))
    problems = check(record, json.load(open(data_path)))
    for p in problems:
        print("FAIL", p)
    if problems:
        return 1
    case = record["case"]
    print(f"PASS export: data seed {case['data_seed']}, change {case['change']}, {len(case['steps'])} logged steps per arm, claims {', '.join(record['claim_ids'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
