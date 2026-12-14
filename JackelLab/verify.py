"""Run each notebook in a fresh local Python kernel, validate and save outputs."""
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent


def execute(path):
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    client = NotebookClient(notebook, kernel_name="python3", timeout=120,
                            record_timing=False, allow_errors=False,
                            resources={"metadata":{"path":str(ROOT)}})
    client.execute()
    cells = [c for c in notebook.cells if c.cell_type=="code"]
    assert all(c.execution_count is not None for c in cells)
    outputs = [out for c in cells for out in c.outputs]
    assert all(out.output_type != "error" for out in outputs)
    nbformat.validate(notebook)
    nbformat.write(notebook, path)
    count = sum('image/png' in item.get('data',{}) for item in outputs)
    print(f'{path.name}   {len(cells)} cells   {count} figures',flush=True)


if __name__=="__main__":
    requested = set(sys.argv[1:])
    paths = [p for p in sorted(ROOT.glob('[0-9][0-9]_*.ipynb')) if not requested or p.name[:2] in requested]
    if not paths:
        raise SystemExit("No notebook matched. Use two-digit numbers.")
    for path in paths:
        execute(path)
    print(f'Passed {len(paths)} notebooks.')

