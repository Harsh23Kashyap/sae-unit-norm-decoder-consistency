import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as r


def test_seal_problems_without_seal(tmp_path):
    assert r.seal_problems(str(tmp_path)) == ["no seal at results/freeze.json"]


def test_refuses_to_run_when_seal_check_fails(monkeypatch, tmp_path):
    monkeypatch.setattr(r, "seal_problems", lambda pkg=None: ["changed: PROTOCOL.md"])
    out = tmp_path / "run"
    assert r.main(["--out-dir", str(out)]) == 2
    assert not out.exists()


def test_refuses_to_reuse_a_run_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(r, "seal_problems", lambda pkg=None: [])
    monkeypatch.setattr(r.integrity, "run_with_receipt", lambda *a, **k: pytest.fail("a cell started"))
    out = tmp_path / "run"
    out.mkdir()
    with pytest.raises(FileExistsError):
        r.main(["--out-dir", str(out)])


def test_cohort_is_fixed_and_disjoint_from_development_draw():
    assert r.COHORT == [1001, 1002, 1003, 1004, 1005, 1006]
    assert 42 not in r.COHORT
    assert set(r.ARMS) == {"standard", "standard_unit_norm"}
