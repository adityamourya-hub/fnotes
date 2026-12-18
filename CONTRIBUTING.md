# Contributing to fnotes

Thanks for helping. fnotes improves most when someone checks a number, finds a result that doesn't reconcile, or explains an idea more clearly than it is explained now. All of those are welcome.

## Ways to contribute

- **Report a wrong number or a failing notebook.** Use the [bug template](https://github.com/adityamourya-hub/fnotes/issues/new?template=bug_report.yml). A hand-derived expected value helps.
- **Propose an experiment.** Use the [idea template](https://github.com/adityamourya-hub/fnotes/issues/new?template=experiment_idea.yml), for example a missing chapter, a negative control or a closed-form check.
- **Improve the writing.** Typos, unclear sentences and missing context in notebooks and guides are good first pull requests.
- **Add a test.** A test that would catch look-ahead, a fee that's charged twice, or a ledger that fails to reconcile is always valuable.

If you plan a larger change, such as a new notebook or a change to a shared ledger, please open an issue first so we can agree on the approach.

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

## Notebook changes

- Keep execution deterministic: fixed seeds and synthetic or bundled data by default.
- Run `python verify.py` inside the affected lab directory to re-execute notebooks and refresh their saved outputs. `python verify.py 00 19` re-runs a subset. This **rewrites** outputs, so start from a clean working copy and review the diff.
- To recompute `Trading_Bot.ipynb`, choose Run All in a kernel with the RL dependencies installed and the repository root as its working directory.
- Keep each notebook's header (source chapters, example settings, trader metric, developer exercise) up to date. When you add or rename a notebook, update [docs/index.md](docs/index.md) and [docs/parameters.md](docs/parameters.md).
- If you change a lab's Python dependencies, update `requirements.txt` and `.binder/requirements.txt` together.

## Scope

The project is for offline study and synthetic-data research. Please do not add:

- live order placement, broker credentials or exchange secrets
- claims that examples are production trading signals or investment advice
- text, figures or exercises copied from the referenced books beyond short citations with chapter references
- market data you don't have the right to redistribute

## Pull requests

Fill in the pull-request template, keep each change focused, and make sure `python check.py` passes. By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE) and that you will follow the [Code of Conduct](CODE_OF_CONDUCT.md).
