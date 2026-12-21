#!/usr/bin/env python3
"""Build styled HTML versions of publication/PUBLICATION.md and publication/NATURE_PAPER.md."""
import os
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = """body{font-family:Georgia,'Times New Roman',serif;max-width:980px;margin:2rem auto;padding:0 1.2rem;line-height:1.55;color:#1a1a1a;background:#fff}
h1,h2,h3{font-family:'Helvetica Neue',Arial,sans-serif;line-height:1.25}
h1{border-bottom:3px solid #333;padding-bottom:.4rem}
h2{margin-top:2.2rem;border-bottom:1px solid #ccc;padding-bottom:.2rem}
table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92em}
th,td{border:1px solid #bbb;padding:.35rem .5rem;vertical-align:top}
th{background:#f2f2f2}
code,pre{font-family:Menlo,Consolas,monospace;background:#f6f6f6}
pre{padding:.8rem;overflow-x:auto;border:1px solid #ddd}
blockquote{border-left:4px solid #999;margin-left:0;padding-left:1rem;color:#444}
img{max-width:100%;height:auto;border:1px solid #ddd;margin:.6rem 0}
em{color:#333}"""


def build(md_path, html_path, title):
    text = open(md_path, encoding="utf-8").read()
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc", "sane_lists"])
    html = (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><style>\n{CSS}\n</style></head><body>{body}</body></html>\n')
    open(html_path, "w", encoding="utf-8").write(html)
    print("wrote", html_path, len(html), "chars")


def main():
    build(os.path.join(ROOT, "publication", "PUBLICATION.md"),
          os.path.join(ROOT, "publication", "PUBLICATION.html"),
          "KI-gestützte 3D-Konstruktion — Publikation")
    build(os.path.join(ROOT, "publication", "NATURE_PAPER.md"),
          os.path.join(ROOT, "publication", "NATURE_PAPER.html"),
          "KI-gestützte 3D-Konstruktion — Nature-Stil-Manuskript")


if __name__ == "__main__":
    main()
