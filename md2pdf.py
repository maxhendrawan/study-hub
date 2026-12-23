"""Render summary Markdown files to PDF (math via KaTeX, Mermaid diagrams, local images).

Usage:
    python md2pdf.py                 # every summary in courses/
    python md2pdf.py file1.md ...    # specific files
PDF goes to <course>/summary_PDF's/<same name>.pdf. Needs internet for KaTeX/Mermaid CDN.
"""
import re
import sys
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent

HTML = """<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<style>
body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #111; }}
h1, h2, h3, h4 {{ break-after: avoid; }}
h1 {{ border-bottom: 2px solid #333; padding-bottom: 4px; }}
h2 {{ border-bottom: 1px solid #aaa; padding-bottom: 2px; margin-top: 1.6em; }}
img {{ max-width: 100%; display: block; margin: 10px auto; page-break-inside: avoid; }}
table {{ border-collapse: collapse; margin: 10px 0; }}
tr {{ break-inside: avoid; }}
th, td {{ border: 1px solid #999; padding: 4px 8px; vertical-align: top; }}
th {{ background: #eee; }}
code {{ background: #f3f3f3; padding: 1px 4px; border-radius: 3px; font-size: 0.92em; }}
pre {{ background: #f6f6f6; padding: 8px; border-radius: 4px; white-space: pre-wrap; page-break-inside: avoid; }}
pre code {{ background: none; padding: 0; }}
pre.mermaid {{ background: none; text-align: center; }}
blockquote {{ border-left: 4px solid #ccc; margin-left: 0; padding-left: 12px; color: #444; }}
hr {{ border: 0; border-top: 1px solid #ccc; }}
/* exercise answer box: <div class="ans" style="height:40mm"></div> */
.ans {{ height: 40mm; border: 1px solid #bbb; border-radius: 4px; margin: 6px 0 18px; break-inside: avoid;
        background: linear-gradient(transparent 7.5mm, #e2e2e2 7.5mm) 0 0 / 100% 7.7mm; }}
.ans::before {{ content: "Answer"; font-size: 8pt; color: #999; padding: 1px 6px; display: block; }}
</style></head><body>{body}
<script>
window.addEventListener('load', async () => {{
  renderMathInElement(document.body, {{delimiters: [
    {{left: '$$', right: '$$', display: true}}, {{left: '\\\\[', right: '\\\\]', display: true}},
    {{left: '\\\\(', right: '\\\\)', display: false}}], throwOnError: false}});
  mermaid.initialize({{startOnLoad: false, theme: 'default'}});
  try {{ await mermaid.run({{querySelector: 'pre.mermaid'}}); }} catch (e) {{ console.error(e); }}
  document.body.dataset.done = '1';
}});
</script></body></html>"""


def to_html(md_text, title):
    # python-markdown needs a blank line before a table; notes often omit it
    md_text = re.sub(r"(?m)^([^|\n].*)\n(\|)", r"\1\n\n\2", md_text)
    # ...and blank lines around $$ display blocks
    md_text = re.sub(r"(?ms)^[ \t]*\$\$.*?\$\$", lambda m: f"\n\n{m.group(0).lstrip()}\n\n", md_text)
    # notes nest lists with 2-3 spaces; python-markdown wants 4 per level
    md_text = re.sub(r"(?m)^( +)(?=[-*] |\d+\. )", lambda m: "    " * ((len(m.group(1)) + 2) // 3), md_text)
    body = markdown.markdown(md_text, extensions=[
        "tables", "sane_lists", "md_in_html", "pymdownx.arithmatex", "pymdownx.superfences",
    ], extension_configs={
        "pymdownx.arithmatex": {"generic": True},
        "pymdownx.superfences": {"custom_fences": [{
            "name": "mermaid", "class": "mermaid",
            "format": lambda src, *a, **k: f'<pre class="mermaid">{src}</pre>'}]},
    })
    return HTML.format(title=title, body=body)


def main(files):
    files = [Path(f).resolve() for f in files] or sorted(ROOT.glob("courses/*/*/summary/*.md"))
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page()
        for md in files:
            html = md.with_suffix(".tmp.html")  # next to md so images/ resolves
            html.write_text(to_html(md.read_text(encoding="utf-8"), md.stem), encoding="utf-8")
            try:
                page.goto(html.as_uri(), timeout=120000)  # CDN can be slow (~9s/file)
                page.wait_for_selector("body[data-done='1']", timeout=120000)
                # summaries -> <course>/summary_PDF's/; any other md -> PDF next to it
                pdf = (md.parent.parent / "summary_PDF's" if md.parent.name == "summary" else md.parent) / (md.stem + ".pdf")
                pdf.parent.mkdir(exist_ok=True)
                page.pdf(path=str(pdf), format="A4", print_background=True,
                         margin={"top": "15mm", "bottom": "15mm", "left": "15mm", "right": "15mm"})
                print("OK ", pdf)
            finally:
                html.unlink()
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
