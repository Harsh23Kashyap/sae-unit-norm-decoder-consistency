import os
import sys
import types

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import sae_synth as s
from analysis import decide

RELEASE = os.path.join(PKG, "private", "code", "sae-feature-consistency", "synthetic")


def test_generate_data_shapes_sparsity_and_determinism():
    a = s.generate_data(8, 16, 200, 3, 7)
    b = s.generate_data(8, 16, 200, 3, 7)
    assert a["A"].shape == (16, 8) and a["X"].shape == (200, 8)
    assert np.allclose(np.linalg.norm(a["A"], axis=1), 1)
    assert ((a["S"] != 0).sum(axis=1) == 3).all() and (a["S"] >= 0).all()
    assert np.array_equal(a["X"], b["X"])


def test_mcc_is_one_under_permutation_and_positive_scaling():
    rng = np.random.RandomState(0)
    A = rng.randn(16, 8)
    B = A[rng.permutation(16)] * rng.uniform(0.5, 2.0, size=(16, 1))
    assert s.mcc(A, B) == pytest.approx(1.0)
    assert s.mcc(A, -B) < 0.9 and s.mcc(A, -B, absolute=True) == pytest.approx(1.0)
    assert s.mcc(A, rng.randn(16, 8)) < 0.9


def test_stacked_models_train_independently():
    d = s.generate_data(8, 16, 300, 3, 1)
    one = s.train("standard", d["X"], d["A"], 20, seeds=[42], log_interval=10)
    two = s.train("standard", d["X"], d["A"], 20, seeds=[42, 43], log_interval=10)
    assert one[-1]["gt_mcc"][0] == pytest.approx(two[-1]["gt_mcc"][0], abs=1e-6)


def test_unit_norm_projection_holds_during_training():
    d = s.generate_data(8, 16, 300, 3, 1)
    h = s.train("standard", d["X"], d["A"], 15, seeds=[42, 43], log_interval=5, unit_norm_decoder=True)
    assert all(abs(v - 1) < 1e-5 for r in h for v in r["dec_norm_mean"])
    free = s.train("standard", d["X"], d["A"], 15, seeds=[42, 43], log_interval=5)
    assert free[0]["dec_norm_mean"][0] == pytest.approx(0.1, abs=1e-5)


@pytest.mark.skipif(not os.path.isdir(RELEASE), reason="release clone not present")
def test_initialization_matches_release_classes():
    for name in ("einops", "plotly", "plotly.graph_objects", "plotly.subplots"):
        sys.modules.setdefault(name, types.ModuleType(name))
    sys.modules["plotly.subplots"].make_subplots = None
    sys.path.insert(0, RELEASE)
    import models
    for kind, ctor in (("standard", lambda: models.AutoEncoder(8, 16)), ("topk", lambda: models.TopKAutoEncoder(8, 16, 3))):
        torch.manual_seed(44)
        ref = ctor()
        ours = s.init_params(kind, 8, 16, 44)
        assert torch.equal(ours["W_dec"], ref.decoder.weight.data)
        assert torch.equal(ours["W_enc"], ref.encoder.weight.data)
        assert torch.equal(ours["b_enc"], ref.encoder.bias.data)


def _cell(final, peak=None, norm_final=1.0, norm_peak=1.0):
    peak = final if peak is None else peak
    return {"final_gt_mcc": final, "decline": peak - final, "norm_final": norm_final, "norm_at_peak": norm_peak}


def test_decision_rule_outcomes():
    ctrl = [_cell(0.66 + 0.01 * i, 0.72, 1.8, 1.2) for i in range(6)]
    up = [_cell(0.76 + 0.01 * i + 0.005 * (i % 2)) for i in range(6)]
    assert decide(up, ctrl)["verdict"] == "supported"
    assert decide(up, ctrl)["mechanism"]["consistent"]
    same = [_cell(c["final_gt_mcc"] + 0.002 * (-1) ** i) for i, c in enumerate(ctrl)]
    assert decide(same, ctrl)["verdict"] == "tie"
    down = [_cell(0.56 + 0.01 * i + 0.004 * (i % 2)) for i in range(6)]
    assert decide(down, ctrl)["verdict"] == "opposite"
    mixed = [_cell(c["final_gt_mcc"] + d) for c, d in zip(ctrl, (0.2, -0.2, 0.1, -0.1, 0.05, 0.0))]
    assert decide(mixed, ctrl)["verdict"] == "inconclusive"
