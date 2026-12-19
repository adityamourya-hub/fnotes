"""A small full-text index of the repository's notebooks for the search and fetch tools."""
from collections import Counter
from functools import lru_cache
import json
import math
import re

from .engines import ROOT

GITHUB = "https://github.com/adityamourya-hub/fnotes/blob/main/"
MAX_FETCH_CHARS = 40_000
_WORD = re.compile(r"[a-z0-9]+")


def _words(text):
    return _WORD.findall(text.lower())


@lru_cache(maxsize=1)
def notebooks():
    docs = []
    paths = [ROOT / "Trading_Bot.ipynb", *sorted(ROOT.glob("*Lab/*.ipynb"))]
    for path in paths:
        cells = json.loads(path.read_text(encoding="utf8"))["cells"]
        prose, outputs = [], []
        for cell in cells:
            src = "".join(cell["source"])
            if cell["cell_type"] == "markdown":
                prose.append(src)
            else:
                prose.append("```python\n" + src + "\n```")
                for out in cell.get("outputs", []):
                    text = out.get("text") or out.get("data", {}).get("text/plain")
                    if text:
                        outputs.append("".join(text)[:2000])
        title = next((m.group(1).strip() for m in (re.search(r"^#\s+(.+)$", p, re.M) for p in prose) if m),
                     path.stem.replace("_", " "))
        rel = path.relative_to(ROOT).as_posix()
        text = "\n\n".join(prose) + "\n\n## Saved outputs\n\n" + "\n\n".join(outputs)
        docs.append({"id": rel[:-6], "title": re.sub(r"[*_`]", "", title), "url": GITHUB + rel,
                     "lab": path.parent.name if path.parent != ROOT else "root", "text": text,
                     "counts": Counter(_words(title) * 3 + _words(text))})
    return docs


def search(query, limit=10):
    terms = _words(query)
    if not terms:
        raise ValueError("Give a few words to search for, e.g. 'delta hedge costs'.")
    docs = notebooks()
    df = {t: sum(1 for d in docs if d["counts"][t]) for t in set(terms)}
    scored = []
    for d in docs:
        score = sum((1 + math.log(d["counts"][t])) * math.log(1 + len(docs) / df[t])
                    for t in terms if d["counts"][t])
        if score:
            scored.append((score, d))
    scored.sort(key=lambda x: -x[0])
    return [{"id": d["id"], "title": d["title"], "url": d["url"]} for _, d in scored[:limit]]


def fetch(doc_id):
    doc_id = doc_id.removesuffix(".ipynb").strip("/")
    for d in notebooks():
        if d["id"] == doc_id:
            text = d["text"]
            if len(text) > MAX_FETCH_CHARS:
                text = text[:MAX_FETCH_CHARS] + "\n\n[truncated; open the url for the full notebook]"
            return {"id": d["id"], "title": d["title"], "text": text, "url": d["url"],
                    "metadata": {"lab": d["lab"], "source": "fnotes notebook"}}
    raise ValueError(f"No notebook with id '{doc_id}'. Use search first; ids look like "
                     "'WilmottLab/19_Validation'.")
