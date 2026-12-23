"""Build docs/STATUS_REPORT.pdf from docs/STATUS_REPORT.md.

No extra packages: a small markdown subset (headings, paragraphs, lists, tables, bold,
italics, code, links) is converted to HTML, then printed to PDF with headless Google Chrome.

Usage (from the project root):  python3 docs/build_status_pdf.py [NAME]
NAME is a file in docs/ without extension (default STATUS_REPORT; FULL_STORY is the long plain version).
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parent
NAME = sys.argv[1] if len(sys.argv) > 1 else "STATUS_REPORT"
SRC = DOCS / f"{NAME}.md"
OUT = DOCS / f"{NAME}.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.45; color: #1a1a1a; }
h1 { font-size: 20pt; margin: 0 0 4pt; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; border-bottom: 1px solid #ccc; padding-bottom: 2pt; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; }
p { margin: 5pt 0; }
ul, ol { margin: 4pt 0 6pt 18pt; padding: 0; }
li { margin: 2pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 9.5pt;
        page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 3pt 5pt; text-align: left; vertical-align: top; }
th { background: #eef1f5; }
code { font-family: Menlo, monospace; font-size: 9pt; background: #f2f2f2; padding: 0 2px; }
a { color: #1a4f8b; text-decoration: none; }
h2, h3 { page-break-after: avoid; }
img { display: block; max-width: 100%; margin: 6pt auto; page-break-inside: avoid; }
blockquote { margin: 6pt 0; padding: 2pt 10pt; border-left: 3px solid #1a4f8b; background: #f4f7fb; }
"""


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def convert(md):
    lines = md.splitlines()
    out, para, i = [], [], 0

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush(); i += 1; continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if m:
            flush()
            out.append(f'<img alt="{html.escape(m.group(1))}" src="{(DOCS / m.group(2)).as_uri()}">')
            i += 1; continue
        if s.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip()); i += 1
            out.append("<blockquote>" + convert("\n".join(quote)) + "</blockquote>")
            continue
        m = re.match(r"^(#{1,3}) (.*)", s)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1; continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            t = ["<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr>"]
            t += ["<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body]
            out.append("".join(t) + "</table>")
            continue
        if re.match(r"^(- |\d+\. )", s):
            flush()
            tag = "ol" if re.match(r"^\d+\. ", s) else "ul"
            out.append(f"<{tag}>")
            while i < len(lines) and lines[i].strip():
                cur = lines[i]
                item = re.match(r"^(\s*)(- |\d+\. )(.*)", cur)
                if item and len(item.group(1)) == 0:
                    text = item.group(3)
                    out.append("<li>")
                    i += 1
                    sub = []
                    while i < len(lines) and lines[i].strip() and lines[i].startswith((" ", "\t")):
                        sub.append(lines[i]); i += 1
                    plain = []
                    while sub and not re.match(r"^\s*(- |\d+\. )", sub[0]):
                        plain.append(sub.pop(0).strip())
                    out[-1] += inline(" ".join([text] + plain))
                    if sub:
                        nested = [re.match(r"^\s*(- |\d+\. )?(.*)", x) for x in sub]
                        if any(n.group(1) for n in nested):
                            stag = "ol" if any(n.group(1) and n.group(1)[0].isdigit() for n in nested) else "ul"
                            items, cur_item = [], None
                            for n in nested:
                                if n.group(1):
                                    if cur_item is not None:
                                        items.append(cur_item)
                                    cur_item = n.group(2)
                                else:
                                    cur_item = (cur_item + " " if cur_item else "") + n.group(2)
                            items.append(cur_item)
                            out.append(f"<{stag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{stag}>")
                    out.append("</li>")
                else:
                    break
            out.append(f"</{tag}>")
            continue
        para.append(s); i += 1
    flush()
    return "\n".join(out)


def main():
    body = convert(SRC.read_text(encoding="utf-8"))
    doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "status.html"
        page.write_text(doc, encoding="utf-8")
        cmd = [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
               f"--print-to-pdf={OUT}", page.as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not OUT.exists():
            sys.exit("PDF build failed:\n" + r.stderr)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
