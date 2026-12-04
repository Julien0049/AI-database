"""Build the appendix PDFs (German: Anlagen) for the final submission (English and German), without extra packages.

Annex A: technical report (Markdown -> HTML -> PDF via headless Google Chrome).
Annex B: static demo page (recorded answers; saved copy of the demo artifact, one language, light print layout).
Optionally prepends the policy brief PDF and merges everything with Apple PDFKit (scripts/pdf_zusammenfuegen.swift), which keeps links.

  .venv/bin/python scripts/anhang_pdf.py --demo <folder with demo index.html and chart PNGs> [--brief-en x.pdf] [--brief-de y.pdf]

Output: export/pdf/ (ignored by Git).
"""
import argparse
import html
import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "export" / "pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MERGE = ROOT / "scripts" / "pdf_zusammenfuegen.swift"  # PDFKit merge that keeps links
DEMO_URL = "https://claude.ai/artifact/Q858wzcfLoHo2rX6qNvSmB"
FILM_URL = "https://claude.ai/artifact/2MA5WJthx5FwzCq8vXvyxd"
REPO_URL = "https://github.com/Julien0049/AI-database"

TEXT = {
    "en": {"report": ROOT / "notes/technical_report_en.md", "annex_a": "Appendix A – Technical Report", "annex_b": "Appendix B – Demo: recorded answers",
           "demo_note": f'Static copy for print. Interactive version (English/German): <a href="{DEMO_URL}">{DEMO_URL}</a>. Presentation film: <a href="{FILM_URL}">{FILM_URL}</a>.'},
    "de": {"report": ROOT / "notes/technischer_bericht_de.md", "annex_a": "Anlage A – Technischer Bericht", "annex_b": "Anlage B – Demo: aufgezeichnete Antworten",
           "demo_note": f'Statische Fassung für den Druck. Interaktive Fassung (Deutsch/Englisch): <a href="{DEMO_URL}">{DEMO_URL}</a>. Präsentationsfilm (Englisch): <a href="{FILM_URL}">{FILM_URL}</a>.'},
}

INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|https?://[^\s)<]+)")


def inline(s):
    out = []
    for part in INLINE.split(s):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append(f"<strong>{inline(part[2:-2])}</strong>")
        elif part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
        elif part.startswith("[") and "](" in part:
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            if url.startswith("http"):
                out.append(f'<a href="{html.escape(url)}">{inline(label)}</a>')
            else:
                out.append(inline(label))
        elif part.startswith("http"):
            url = part.rstrip(".,;:")
            out.append(f'<a href="{html.escape(url)}">{html.escape(url)}</a>' + html.escape(part[len(url):]))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(f"<em>{inline(part[1:-1])}</em>")
        else:
            out.append(html.escape(part))
    return "".join(out)


def md_to_html(src):
    lines = src.read_text().splitlines()
    out, para, i = [], [], 0
    lists = []  # stack of ("ul"|"ol", indent)

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(x.strip() for x in para))}</p>")
            para.clear()

    def close_lists(to=0):
        while len(lists) > to:
            out.append(f"</{lists.pop()[0]}>")

    while i < len(lines):
        line, s = lines[i], lines[i].strip()
        m_ul = re.match(r"^(\s*)[-*]\s+(.*)", line)
        m_ol = re.match(r"^(\s*)\d+\.\s+(.*)", line)
        if s.startswith("```"):
            flush(); close_lists()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            out.append("<pre>" + html.escape("\n".join(code)) + "</pre>")
        elif not s or s == "---":
            flush()
            if not s and not (i + 1 < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i + 1])):
                close_lists()
        elif m := re.match(r"^(#{1,4})\s+(.*)", s):
            flush(); close_lists()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif s.startswith("|"):
            flush(); close_lists()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            t = ["<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"]
            t += ["<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:]]
            out.append("".join(t) + "</tbody></table>")
            continue
        elif m := re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", s):
            flush(); close_lists()
            img = (src.parent / m.group(2)).resolve()
            out.append(f'<figure><img src="{img.as_uri()}" alt="{html.escape(m.group(1))}"><figcaption>{inline(m.group(1))}</figcaption></figure>')
        elif m_ul or m_ol:
            flush()
            m = m_ul or m_ol
            kind, ind = ("ul" if m_ul else "ol"), len(m.group(1))
            while lists and lists[-1][1] > ind:
                out.append(f"</{lists.pop()[0]}>")
            if not lists or lists[-1][1] < ind:
                out.append(f"<{kind}>"); lists.append((kind, ind))
            out.append(f"<li>{inline(m.group(2))}</li>")
        elif s.startswith(">"):
            flush(); close_lists()
            out.append(f"<blockquote>{inline(s.lstrip('> ').strip())}</blockquote>")
        else:
            if lists and line.startswith("  "):
                out[-1] = out[-1][:-5] + " " + inline(s) + "</li>"
            else:
                para.append(line)
        i += 1
    flush(); close_lists()
    return "\n".join(out)


REPORT_CSS = """
@page { size: A4; margin: 20mm 20mm 22mm; }
body { font-family: Arial, "Helvetica Neue", Helvetica, sans-serif; font-size: 10.5pt; line-height: 1.4; color: #000; }
.annex { font-size: 14pt; color: #595959; margin-bottom: 12pt; }
h1 { font-size: 14pt; font-weight: normal; line-height: 1.25; margin: 0 0 12pt; color: #595959; }
h2 { font-size: 11.5pt; font-weight: bold; margin: 16pt 0 4pt; color: #000; break-after: avoid; }
h3 { font-size: 10.5pt; font-weight: bold; margin: 10pt 0 3pt; color: #000; break-after: avoid; }
h4 { font-size: 10.5pt; font-weight: bold; font-style: italic; margin: 8pt 0 3pt; break-after: avoid; }
p { margin: 0 0 6pt; text-align: justify; hyphens: auto; }
ul, ol { margin: 0 0 6pt; padding-left: 18pt; }
li { margin: 0 0 2pt; text-align: justify; hyphens: auto; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9pt; break-inside: avoid; }
th, td { border: 1px solid #999; padding: 3pt 5pt; text-align: left; vertical-align: top; }
th { background: #eee; }
code { font-family: Menlo, monospace; font-size: 8.8pt; }
pre { font-family: Menlo, monospace; font-size: 8pt; background: #f3f3f3; padding: 8pt; white-space: pre-wrap; break-inside: avoid; }
figure { margin: 8pt 0 12pt; break-inside: avoid; }
figure img { width: 80%; }
figcaption { font-size: 9.5pt; color: #000; }
blockquote { margin: 0 0 6pt 14pt; font-style: italic; }
a { color: #1155cc; text-decoration: underline; word-break: break-all; hyphens: none; }
code { hyphens: none; }
"""

DEMO_PRINT_CSS = """
@page { size: A4; margin: 20mm 20mm 22mm; }
:root, :root[data-theme="light"] { --bg: #fff; --paper: #fff; --ink: #000; --ink-2: #444; --rule: #bbb; --accent: #000; --accent-soft: #f2f2f2; --mark: #e6e6e6;
  --warn-bg: #f7f7f7; --warn-ink: #000; --warn-rule: #888; --font-body: Arial, "Helvetica Neue", Helvetica, sans-serif; --font-mono: Arial, "Helvetica Neue", Helvetica, sans-serif; }
html, body { background: #fff !important; }
body { padding: 0 !important; font-size: 10.5pt !important; font-family: Arial, "Helvetica Neue", Helvetica, sans-serif !important; }
h1 { font-size: 14pt !important; font-weight: normal !important; color: #595959 !important; }
h2 { font-size: 11.5pt !important; font-weight: bold !important; break-after: avoid; }
h3 { font-size: 10.5pt !important; font-weight: bold !important; }
.eyebrow, .label, .case-no, .sources .n, .answer sup { letter-spacing: 0 !important; text-transform: none !important; }
.fact b { font-size: 14pt !important; }
.lang { display: none !important; }
.case, figure, .facts { break-inside: avoid; }
.wrap { gap: 16px !important; max-width: none !important; }
a { color: #1155cc !important; }
.annex-note { font-size: 10pt; color: #000; margin: 0; }
.annex-head { font-size: 14pt; color: #595959; }
"""


def chrome_pdf(html_file, pdf):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", html_file.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build(lang, demo_dir, brief):
    t = TEXT[lang]
    # intermediate files go to the system temp folder (cleared by macOS), so export/pdf/ only holds results
    work = pathlib.Path(tempfile.mkdtemp(prefix=f"appendix_{lang}_"))
    OUT.mkdir(parents=True, exist_ok=True)
    # Annex A
    body = re.sub(r"<h1>.*?</h1>", "", md_to_html(t["report"]), count=1)  # the annex heading replaces the report title
    page = f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{t["annex_a"]}</title><style>{REPORT_CSS}</style></head><body><div class="annex">{t["annex_a"]}</div>{body}</body></html>'
    (work / "annex_a.html").write_text(page)
    chrome_pdf(work / "annex_a.html", work / "annex_a.pdf")
    # Annex B
    demo = (demo_dir / "index.html").read_text()
    demo = re.sub(r"<script>.*?</script>", "", demo, flags=re.S)
    demo = re.sub(r'<div class="topline">.*?</div>\s*</div>', "", demo, count=1, flags=re.S)  # eyebrow and language switch
    demo = re.sub(r"<h1>.*?</h1>", "", demo, count=1, flags=re.S)  # the annex heading replaces the page title
    demo = demo.replace('<div class="wrap">', f'<div class="wrap"><div class="annex-head">{t["annex_b"]}</div><p class="annex-note">{t["demo_note"]}</p>', 1)
    demo = demo.replace("</style>", DEMO_PRINT_CSS + "</style>", 1)
    for png in ("modellgroesse_fehler_en.png", "modellgroesse_fehler_de.png"):
        shutil.copy(ROOT / "notes/abbildungen" / png, work / png)
    page = f'<!doctype html><html lang="{lang}" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>{demo}</body></html>'
    (work / "annex_b.html").write_text(page)
    chrome_pdf(work / "annex_b.html", work / "annex_b.pdf")
    parts = [work / "annex_a.pdf", work / "annex_b.pdf"]
    name = "anlagen_de.pdf" if lang == "de" else "appendices_en.pdf"
    if brief:
        parts.insert(0, pathlib.Path(brief))
        name = "policy_brief_mit_anlagen_de.pdf" if lang == "de" else "policy_brief_with_appendices_en.pdf"
    target = OUT / name
    subprocess.run(["swift", str(MERGE), str(target)] + [str(p) for p in parts], check=True, stdout=subprocess.DEVNULL)
    print(target)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", required=True, help="folder with the saved demo index.html")
    ap.add_argument("--brief-en")
    ap.add_argument("--brief-de")
    ap.add_argument("--lang", nargs="*", default=["en", "de"])
    a = ap.parse_args()
    for lang in a.lang:
        build(lang, pathlib.Path(a.demo), a.brief_en if lang == "en" else a.brief_de)
