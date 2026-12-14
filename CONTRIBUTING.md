# Contributing

## Environment

Use Python 3.11 or newer. Create an isolated environment and install the repository dependencies:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip build
.venv/bin/python -m pip install -r requirements.txt
```

## Verification

To include the reinforcement learning tests, install `.venv/bin/python -m pip install -r requirements-rl.txt`. Run the suite from the repository root:

```bash
.venv/bin/python check.py
```

Build and smoke-test the installable module with:

```bash
.venv/bin/python -m build
.venv/bin/python -m pip install --force-reinstall dist/*.whl
.venv/bin/python -c "import technical_indicators"
```

## Scope

The project is for offline study and synthetic-data research. Do not add live order placement, broker credentials, exchange secrets, or claims that examples constitute production trading signals.

To recompute Trading_Bot.ipynb, choose Run All in a kernel with the RL dependencies installed and the repository root as its working directory.

For notebook changes, preserve deterministic local execution and saved execution records. Run `python verify.py` inside the affected lab directory when recomputing notebook outputs.
