"""Markdown → Word (.docx) für die Projektdokumente, ohne pandoc (nur python-docx).

Deckt die in `notes/` verwendeten Elemente ab: Überschriften, Absätze, Aufzählungen (auch eingerückt),
nummerierte Listen, Tabellen, Bilder, Zitate, Codeblöcke, **fett**, *kursiv*, `Code`, [Links](url).
Ausgabe nach `export/` (von Git ignoriert); die Markdown-Dateien bleiben das Original.

  .venv/bin/python scripts/md_zu_docx.py notes/technischer_bericht_de.md notes/policy_brief_stichpunkte.md
"""
import pathlib
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "export"
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def add_inline(par, text, base_bold=False, base_italic=False):
    for part in INLINE.split(text):
        if not part:
            continue
        bold, italic, mono = base_bold, base_italic, False
        if part.startswith("**") and part.endswith("**"):
            part, bold = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part, mono = part[1:-1], True
        elif part.startswith("[") and "](" in part:
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            part = label if url.startswith(("http", "#")) is False else f"{label} ({url})" if not url.startswith("#") else label
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, italic = part[1:-1], True
        run = par.add_run(part)
        run.bold, run.italic = bold or None, italic or None
        if mono:
            run.font.name = "Menlo"
            run.font.size = Pt(9.5)


def shade(cell, hex_color):
    tc = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc.append(shd)


def table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=0, cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for i, r in enumerate(cells):
        row = t.add_row().cells
        for j in range(ncol):
            p = row[j].paragraphs[0]
            add_inline(p, r[j] if j < len(r) else "", base_bold=(i == 0))
            for run in p.runs:
                run.font.size = Pt(9.5)
            if i == 0:
                shade(row[j], "E3EEF5")
    doc.add_paragraph()


def convert(src):
    src = pathlib.Path(src)
    lines = src.read_text().splitlines()
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(11)
    for lvl, size in ((1, 18), (2, 14), (3, 12), (4, 11)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name, h.font.size, h.font.color.rgb = "Calibri", Pt(size), RGBColor(0x1E, 0x3A, 0x5A)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2)
        s.top_margin = s.bottom_margin = Cm(2)

    i, para = 0, []

    def flush():
        if para:
            add_inline(doc.add_paragraph(), " ".join(x.strip() for x in para))
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            flush()
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                p = doc.add_paragraph()
                r = p.add_run(lines[i])
                r.font.name, r.font.size = "Menlo", Pt(9)
                p.paragraph_format.space_after = Pt(0)
                i += 1
            doc.add_paragraph()
        elif not s:
            flush()
        elif s == "---":
            flush()
        elif m := re.match(r"^(#{1,4})\s+(.*)", s):
            flush()
            h = doc.add_heading(level=len(m.group(1)))
            add_inline(h, m.group(2))
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            table(doc, rows)
            continue
        elif m := re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", s):
            flush()
            img = (src.parent / m.group(2)).resolve()
            if img.exists():
                doc.add_picture(str(img), width=Cm(16))
                cap = doc.add_paragraph()
                add_inline(cap, f"*{m.group(1)}*")
        elif m := re.match(r"^(\s*)[-*]\s+(.*)", line):
            flush()
            depth = len(m.group(1)) // 2
            p = doc.add_paragraph(style="List Bullet 2" if depth else "List Bullet")
            add_inline(p, m.group(2))
        elif m := re.match(r"^(\s*)\d+\.\s+(.*)", line):
            flush()
            p = doc.add_paragraph(style="List Number 2" if len(m.group(1)) >= 2 else "List Number")
            add_inline(p, m.group(2))
        elif s.startswith(">"):
            flush()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            add_inline(p, s.lstrip("> ").strip(), base_italic=True)
        else:
            para.append(line)
        i += 1
    flush()
    OUT.mkdir(exist_ok=True)
    out = OUT / (src.stem + ".docx")
    doc.save(out)
    return out


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(convert(f))
