"""Load the repository's own research modules so the server reuses, not copies, them.

Several labs ship a module called models.py or paper.py, so the Wilmott versions are
loaded from their file paths under unique names instead of through sys.path.
"""
from importlib import util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def _load(name, path):
    spec = util.spec_from_file_location(name, path)
    module = util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import technical_indicators as indicators  # noqa: E402

models = _load("fnotes_wilmott_models", ROOT / "WilmottLab" / "models.py")
paper = _load("fnotes_wilmott_paper", ROOT / "WilmottLab" / "paper.py")
