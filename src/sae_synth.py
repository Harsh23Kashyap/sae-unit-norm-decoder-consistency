"""Synthetic SAE consistency experiment, reimplemented from the released code.

Follows synthetic/generate_data.py, synthetic/models.py, synthetic/utils.py and the training
cells of group_sae.ipynb and group_topksae.ipynb at commit 32da471c of
https://github.com/xiangchensong/sae-feature-consistency (Apache-2.0). Differences from the
release: the five models of one arm train as one stacked tensor (Adam is elementwise, so each
model's update is unchanged), and an optional unit-norm decoder projection for the extension.
"""
import itertools

import numpy as np
import torch
from scipy.optimize import linear_sum_assignment
from torch import nn


def generate_data(n, m, N, k, seed):
    """Same draw order as the release: A (m x n) row-normalized, then per sample k indices and |N(0,1)| values."""
    rng = np.random.RandomState(seed)
    A = rng.randn(m, n)
    A = A / np.linalg.norm(A, axis=1, keepdims=True)
    S = np.zeros((N, m))
    for i in range(N):
        idx = rng.choice(m, k, replace=False)
        S[i, idx] = np.abs(rng.randn(k))
    with np.errstate(all="ignore"):  # numpy 2.2 with Accelerate raises spurious FP flags in matmul on arm64
        X = S @ A
    assert np.isfinite(X).all()
    return {"A": A, "S": S, "X": X}


def mcc(A, B, absolute=False):
    """Mean matched cosine over a Hungarian one-to-one matching of rows. absolute=False is the released utils.MCC."""
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    An = A / np.where(np.linalg.norm(A, axis=1, keepdims=True) == 0, 1, np.linalg.norm(A, axis=1, keepdims=True))
    Bn = B / np.where(np.linalg.norm(B, axis=1, keepdims=True) == 0, 1, np.linalg.norm(B, axis=1, keepdims=True))
    with np.errstate(all="ignore"):
        sim = An @ Bn.T
    if absolute:
        sim = np.abs(sim)
    r, c = linear_sum_assignment(1 - sim)
    return float(sim[r, c].mean())


def pairwise_mcc(dicts, absolute=False):
    return float(np.mean([mcc(a, b, absolute) for a, b in itertools.combinations(dicts, 2)]))


def init_params(kind, activation_dim, dict_size, seed):
    """Initial weights with the release's RNG consumption order under torch.manual_seed(seed)."""
    torch.manual_seed(seed)
    if kind == "standard":
        enc = nn.Linear(activation_dim, dict_size, bias=True)
        nn.Linear(dict_size, activation_dim, bias=False)
        w = torch.randn(activation_dim, dict_size)
        w = w / w.norm(dim=0, keepdim=True) * 0.1
        return {"W_enc": w.T.clone(), "b_enc": enc.bias.data.clone(), "W_dec": w.clone(), "b": torch.zeros(activation_dim)}
    if kind == "topk":
        dec = nn.Linear(dict_size, activation_dim, bias=False)
        W_dec = dec.weight.data / (dec.weight.data.norm(dim=0, keepdim=True) + torch.finfo(torch.float32).eps)
        nn.Linear(activation_dim, dict_size)
        return {"W_enc": W_dec.T.clone(), "b_enc": torch.zeros(dict_size), "W_dec": W_dec.clone(), "b": torch.zeros(activation_dim)}
    raise ValueError(kind)


class StackedSAE(nn.Module):
    """M independent SAEs of one kind; parameters carry a leading model axis."""

    def __init__(self, kind, activation_dim, dict_size, seeds, k=None):
        super().__init__()
        self.kind, self.k = kind, k
        ps = [init_params(kind, activation_dim, dict_size, s) for s in seeds]
        for name in ("W_enc", "b_enc", "W_dec", "b"):
            setattr(self, name, nn.Parameter(torch.stack([p[name] for p in ps])))

    def forward(self, x):
        xc = x.unsqueeze(0) - self.b.unsqueeze(1)
        pre = torch.relu(torch.einsum("mnd,mfd->mnf", xc, self.W_enc) + self.b_enc.unsqueeze(1))
        if self.kind == "topk":
            top = pre.topk(self.k, dim=-1, sorted=False)
            f = torch.zeros_like(pre).scatter_(-1, top.indices, top.values)
        else:
            f = pre
        x_hat = torch.einsum("mnf,mdf->mnd", f, self.W_dec) + self.b.unsqueeze(1)
        return x_hat, f

    def dictionaries(self):
        return [w.T.detach().cpu().numpy() for w in self.W_dec]

    @torch.no_grad()
    def project_decoder(self):
        self.W_dec.data /= self.W_dec.data.norm(dim=1, keepdim=True) + torch.finfo(torch.float32).eps


def losses(model, x, l1_coeff):
    x_hat, f = model(x)
    rec = ((x.unsqueeze(0) - x_hat) ** 2).mean(dim=(1, 2))
    l1 = f.abs().sum(dim=-1).mean(dim=1)
    l0 = (f != 0).float().sum(dim=-1).mean(dim=1)
    return rec, l1, l0


def train(kind, X, A_true, steps, seeds, lr=1e-4, l1_coeff=1e-2, k=3, log_interval=100,
          unit_norm_decoder=False, on_eval=None, return_model=False):
    """Full-batch Adam as in the release; evaluates at step % log_interval == 0 before the update, and once after the last step."""
    x = torch.tensor(X, dtype=torch.float32)
    d, f = X.shape[1], A_true.shape[0]
    model = StackedSAE(kind, d, f, seeds, k=k if kind == "topk" else None)
    if unit_norm_decoder:
        model.project_decoder()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    history = []

    def evaluate(step):
        with torch.no_grad():
            rec, l1, l0 = losses(model, x, l1_coeff)
        dicts = model.dictionaries()
        rec_ = {
            "step": step,
            "gt_mcc": [mcc(A_true, D) for D in dicts],
            "gt_mcc_abs": [mcc(A_true, D, absolute=True) for D in dicts],
            "pw_mcc": pairwise_mcc(dicts),
            "rec_loss": rec.tolist(), "l1": l1.tolist(), "l0": l0.tolist(),
            "dec_norm_mean": model.W_dec.detach().norm(dim=1).mean(dim=1).tolist(),
        }
        history.append(rec_)
        if on_eval:
            on_eval(rec_)

    for step in range(steps):
        if step % log_interval == 0:
            evaluate(step)
        opt.zero_grad()
        rec, l1, _ = losses(model, x, l1_coeff)
        (rec + l1_coeff * l1).sum().backward()
        opt.step()
        if unit_norm_decoder:
            model.project_decoder()
    evaluate(steps)
    return (history, model) if return_model else history
