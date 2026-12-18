"""Build the fnotes website: README as the home page, docs, lab readers and notebooks.

Usage: python tools/build_site.py [OUTPUT_DIR]   (default: _site)
Needs: pip install nbconvert markdown
"""
import os, re, shutil, sys, posixpath
from pathlib import Path
import markdown, nbformat
from nbconvert import HTMLExporter
from bs4 import BeautifulSoup
from pygments.formatters import HtmlFormatter

REPO = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else REPO / "_site").resolve()
SLUG = os.environ.get("GITHUB_REPOSITORY", "adityamourya-hub/fnotes")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
GH = f"https://github.com/{SLUG}/blob/{BRANCH}/"
TREE = f"https://github.com/{SLUG}/tree/{BRANCH}/"
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600&family=Inter:wght@400;600&display=swap" rel="stylesheet">')
MATHJAX = ('<script>window.MathJax={tex:{inlineMath:[["$","$"],["\\\\(","\\\\)"]],displayMath:[["$$","$$"],["\\\\[","\\\\]"]],processEscapes:true}};</script>'
           '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-chtml.min.js"></script>')

LABS = ["WilmottLab", "BjorkLab", "JackelLab", "MusielaLab", "LevyLab"]

def nav(depth):
    up = "../" * depth
    links = [f'<a href="{up}index.html">fnotes</a>', f'<a href="{up}docs/index.html">All 81 notebooks</a>',
             f'<a href="{up}docs/experiments.html">Investigations</a>']
    links += [f'<a href="{up}{l}/Reader.html">{l[:-3]}</a>' for l in LABS]
    links.append(f'<a href="https://github.com/{SLUG}">GitHub</a>')
    return '<nav class="top scroll">' + "".join(links) + "</nav>"

def page(title, body, depth, extra_head="", search=None, cls="doc"):
    up = "../" * depth
    meta = f'<meta name="claude:search" content="{search}">' if search else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>{meta}
{FONTS}<link rel="stylesheet" href="{up}site.css">{extra_head}
</head><body class="{cls}">{nav(depth)}<main>{body}</main>
<footer>fnotes · MIT licensed · <a href="https://github.com/{SLUG}">source on GitHub</a></footer>
</body></html>"""

# ---------- shared CSS ----------
pyg = HtmlFormatter(style="default").get_style_defs(".highlight")
(OUT / "site.css").write_text("""
:root{color-scheme:light dark;--bg:light-dark(#fff,#0d0e18);--ink:light-dark(#14110f,#e8e8ef);--mut:light-dark(#5b5f6b,#a3a7b6);--acc:light-dark(#1d2bd8,#8c96ff);--line:light-dark(#e3e5ea,#262838);--code:light-dark(#f5f6f8,#161827)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}
a{color:var(--acc)}
h1,h2,h3{font-family:Spectral,Georgia,serif;font-weight:600;line-height:1.1}
h1{font-size:clamp(32px,5vw,48px)}h2{font-size:28px;margin-top:2em}h3{font-size:21px}
nav.top{display:flex;gap:18px;padding:12px max(16px,calc(50vw - 600px));background:#1d2bd8;white-space:nowrap}
nav.top a{color:#fff;text-decoration:none;font-weight:600;font-size:14px;padding:8px 0}
nav.top a:first-child{font-family:Spectral,serif;font-size:18px}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px}
body.nb main{max-width:1040px}
pre,.scroll{overflow-x:auto}code{overflow-wrap:anywhere}
pre{background:var(--code);padding:12px 14px;border-radius:6px;font-size:13.5px;line-height:1.45}
:not(pre)>code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:.9em}
table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14.5px;margin:1em 0}
th,td{border-bottom:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
img{max-width:100%;height:auto}
footer{border-top:1px solid var(--line);color:var(--mut);font-size:14px;padding:20px 16px;text-align:center}
.hero{width:100%;border-radius:8px;margin:8px 0 16px}
/* notebook cells */
.jp-Cell{margin:14px 0}.jp-InputPrompt,.jp-OutputPrompt{display:none}
.jp-CodeCell .jp-InputArea pre{border-left:3px solid var(--acc)}
.jp-OutputArea pre{background:transparent;padding:4px 0;border:0}
.jp-RenderedHTMLCommon table,.dataframe{font-size:13px}
.jp-OutputArea-output{overflow-x:auto}
.jp-RenderedImage img{background:#fff;border-radius:4px}
.nbhead{color:var(--mut);font-size:14px}
""" + pyg + "\n@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .highlight *{color:inherit!important;background:none!important}}\n:root[data-theme=dark] .highlight *{color:inherit!important;background:none!important}\n")

# ---------- link rewriting ----------
site_files = set()  # repo-relative paths that will exist in site (as their site name)

def site_name(repo_rel):
    if repo_rel == "README.md":
        return "index.html"
    if repo_rel.endswith(".md"):
        return repo_rel[:-3] + ".html"
    if repo_rel.endswith(".ipynb"):
        return repo_rel[:-6] + ".html"
    return repo_rel

def rewrite(html, repo_rel_of_page):
    soup = BeautifulSoup(html, "html.parser")
    page_dir = posixpath.dirname(repo_rel_of_page)
    page_site = site_name(repo_rel_of_page)
    for tag, attr in (("a", "href"), ("img", "src"), ("link", "href"), ("script", "src")):
        for el in soup.find_all(tag):
            v = el.get(attr)
            if not v:
                continue
            if re.match(r"^(https?:|data:|mailto:|#|javascript:|//)", v):
                continue
            if tag in ("link", "script"):
                continue
            path, _, frag = v.partition("#")
            path = path.split("?")[0]
            target = posixpath.normpath(posixpath.join(page_dir, path)) if path else repo_rel_of_page
            if target.startswith(".."):
                continue
            full = REPO / target
            if target in site_files or site_name(target) in site_files:
                new = posixpath.relpath(site_name(target), posixpath.dirname(page_site) or ".")
            elif full.is_dir():
                if (REPO / target / "Reader.html").exists() and target in LABS:
                    new = posixpath.relpath(f"{target}/Reader.html", posixpath.dirname(page_site) or ".")
                else:
                    new = TREE + target
            else:
                new = GH + target
            el[attr] = new + ("#" + frag if frag else "")
    return str(soup)

# collect what will exist
md_files = ["README.md", "CHANGELOG.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md"] + \
    [str(p.relative_to(REPO)) for p in (REPO / "docs").glob("*.md")]
notebooks = sorted(str(p.relative_to(REPO)) for p in REPO.rglob("*.ipynb") if ".git" not in p.parts)
readers = [f"{l}/Reader.html" for l in LABS if (REPO / l / "Reader.html").exists()]
figs = [str(p.relative_to(REPO)) for p in (REPO / "docs" / "figures").glob("*")]
for f in md_files + notebooks + readers + figs:
    site_files.add(site_name(f))

for f in figs:
    (OUT / f).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO / f, OUT / f)

# ---------- markdown pages ----------
md = markdown.Markdown(extensions=["tables", "fenced_code", "codehilite", "toc", "md_in_html", "attr_list"],
                       extension_configs={"codehilite": {"guess_lang": False}})
for f in md_files:
    text = (REPO / f).read_text(encoding="utf-8").replace("<div align=\"center\">", "<div align=\"center\" markdown=\"1\">")
    md.reset()
    body = md.convert(text)
    title_m = re.search(r"^#\s+(.+)$", text, re.M)
    title = "fnotes · quant-finance textbooks as runnable notebooks" if f == "README.md" else \
        f"{title_m.group(1).strip() if title_m else Path(f).stem} · fnotes"
    depth = f.count("/")
    search = None
    if f == "README.md":
        body = body.replace('<img ', '<img class="hero" ', 1)
    html = page(title, body, depth, search=search)
    out = OUT / site_name(f)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rewrite(html, f), encoding="utf-8")

# ---------- readers ----------
for f in readers:
    html = (REPO / f).read_text(encoding="utf-8")
    (OUT / f).parent.mkdir(parents=True, exist_ok=True)
    (OUT / f).write_text(rewrite(html, f), encoding="utf-8")

# ---------- notebooks ----------
exp = HTMLExporter(template_name="basic")
exp.exclude_input_prompt = True
exp.exclude_output_prompt = True
for i, f in enumerate(notebooks, 1):
    nb = nbformat.read(REPO / f, as_version=4)
    body, _ = exp.from_notebook_node(nb)
    title_m = None
    for c in nb.cells:
        if c.cell_type == "markdown":
            title_m = re.search(r"^#\s+(.+)$", c.source, re.M)
            if title_m:
                break
    title = (title_m.group(1).strip() if title_m else Path(f).stem.replace("_", " "))
    title = re.sub(r"[*_`]", "", title)
    depth = f.count("/")
    head = (f'<p class="nbhead">{posixpath.dirname(f) or "fnotes"} / {Path(f).name} · '
            f'<a href="{GH}{f}">view on GitHub</a> · '
            f'<a href="https://mybinder.org/v2/gh/{SLUG}/{BRANCH}?urlpath=lab/tree/{f}">run on Binder</a></p>')
    html = page(f"{title} · fnotes", head + body, depth, extra_head=MATHJAX, cls="nb")
    out = OUT / site_name(f)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rewrite(html, f), encoding="utf-8")
    print(f"[{i}/{len(notebooks)}] {f}", flush=True)

print("done")
