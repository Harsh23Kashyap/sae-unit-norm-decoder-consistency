# Environment setup

Needs Python 3.11 and uv. No GPU, no network after the first install.

```
cd environment
uv sync --python 3.11
.venv/bin/python -m pytest -q ../tests
```

`uv sync` installs exactly what uv.lock pins (numpy 2.2.6, scipy 1.15.3, torch 2.6.0, pytest 8.4.2). On a fresh machine it downloads the wheels the first time. Torch 2.6.0 has CPU wheels for macOS arm64 and Linux x86_64.

Run training with one torch thread. The scripts set it themselves; on a shared machine more threads made each step slower.

The initialization test reads the released repository from private/code/sae-feature-consistency/synthetic and is skipped when that clone is absent.
