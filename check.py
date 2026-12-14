"""Run isolated lab tests and audit all saved Jupyter cells."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
for folder in [root, *sorted(root.glob("*Lab"))]:
    subprocess.run([sys.executable, "-m", "unittest"], cwd=folder, check=True)

paths = sorted(root.glob("*Lab/*.ipynb"))
if not paths:
    raise RuntimeError("No labs found")
count = 0
for path in paths:
    cells = json.loads(path.read_text(encoding="utf8"))["cells"]
    code = [cell for cell in cells if cell["cell_type"] == "code"]
    if not code or any(c["execution_count"] is None or
                       any(o["output_type"] == "error" for o in c["outputs"]) for c in code):
        raise RuntimeError(f"Check execution of {path}")
    if not any(c["outputs"] for c in code):
        raise RuntimeError(f"No output saved in {path}")
    count += len(code)
print(f"Verified saved state of {len(paths)} notebooks and {count} code cells.")
