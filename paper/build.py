"""Render the report, technical document and mathematics to PDF with Edge (Windows).   python paper/build.py"""
import html
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).parent


def inline(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s))
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)


def convert(text):
    out = []
    for block in re.split(r"\n\s*\n", text):
        lines = block.strip().splitlines()
        while lines and lines[0].startswith("#"):
            level = len(lines[0]) - len(lines[0].lstrip("#"))
            out.append(f"<h{level}>{inline(lines.pop(0).lstrip('# '))}</h{level}>")
        if not lines:
            continue
        if lines[0].startswith("|"):
            rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines if not set(l) <= set("|-: ")]
            out.append("<table>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
                                           for r in rows) + "</table>")
        elif block.strip("\n").startswith("    "):
            out.append(f"<pre>{html.escape(chr(10).join(lines))}</pre>")
        elif lines[0].startswith("- "):
            items = re.split(r"\n- ", "\n".join(lines)[2:])
            out.append("<ul>" + "".join(f"<li>{inline(' '.join(i.split()))}</li>" for i in items) + "</ul>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "".join(out)


STYLE = """@page{size:A4;margin:18mm}body{font:10.5pt/1.5 'Segoe UI',sans-serif}h1{font:500 19pt Georgia,serif}
h2{font:500 13.5pt Georgia,serif;border-bottom:1px solid #222}h3{font:500 11.5pt Georgia,serif}
table{border-collapse:collapse;width:100%;font-size:9pt;break-inside:avoid}td{border:1px solid #bbb;padding:2px 6px}
pre{font:9pt Consolas,monospace;background:#f6f6f6;padding:6px;white-space:pre-wrap}
tr:first-child td{font-weight:600;background:#f2f2f2}svg{width:100%;height:auto;break-inside:avoid}"""
FIGURES = "<h2>Figures: unsafe rate against completion</h2>" + "".join(
    f.read_text(encoding="utf-8") for f in sorted((HERE.parent / "analysis").glob("frontier-*.svg")))
for source, name, extra in ((HERE / "report.md", "report", FIGURES), (HERE.parent / "TECHNICAL.md", "technical", ""),
                            (HERE / "mathematics.md", "mathematics", "")):
    page = f'<!doctype html><meta charset="utf-8"><style>{STYLE}</style>' + convert(
        source.read_text(encoding="utf-8")) + extra
    tmp = Path(tempfile.mkdtemp())
    (tmp / "r.html").write_text(page, encoding="utf-8")
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu",
                    f"--user-data-dir={tmp / 'edge'}", "--no-pdf-header-footer",
                    f"--print-to-pdf={HERE / (name + '.pdf')}", (tmp / "r.html").as_uri()], timeout=120,
                   capture_output=True)
    data = (HERE / (name + ".pdf")).read_bytes()
    print(name, len(data), "bytes,", len(re.findall(rb"/Type\s*/Page\b", data)), "pages")
