"""Build a shareable PDF of Supplementary file 1 (characteristics of included records).

Reads the Excel file made by build_supplementary_characteristics.py, lays it out as an
A4 landscape table in Word (python-docx), and exports it to PDF with Word (COM).
Related columns are grouped into one cell so that each record fits on readable rows.
No values are changed, except that author lists longer than three names are shortened.

    py tools/build_supplementary_pdf.py

Never overwrites an existing PDF.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "Report-revision" / "Supplementary file 1 - Characteristics of included records v2 (321 records).xlsx"
OUT = REPO / "Report-revision" / "Supplementary file 1 - Characteristics of included records v2 (321 records).pdf"
FONT = "Arial"
BODY_PT = 6.5

DESIGN = {"SR": "Systematic review", "scoping": "Scoping review", "RCT": "RCT",
          "mixed-methods": "Mixed methods", "qualitative": "Qualitative", "other": "Other"}

INTRO = [
    "Each row is one of the 321 records included in the review (327 reports; six reports are "
    "linked to another record). Records are in alphabetical order of the author list, as "
    "extracted; records with no authors are at the end.",
    "Values are as extracted from each record. Extraction used two large language models with "
    "human verification (Section 2.3 of the report). Some errors may remain.",
    "Architecture is the extracted description of how the system was built. It is not the "
    "grouped category used in Table 1 of the report.",
    "A blank item means that the record did not report it, or that it did not apply. "
    "Author lists with more than three names are shortened.",
    "The quality flag was recorded for each record. It was not used to weight or exclude "
    "evidence (Section 2.4 of the report).",
    "Abbreviations: L&MIC, low- and middle-income country; SSA, sub-Saharan Africa; "
    "RCT, randomized controlled trial; RQ, review question. Review questions: 1a effectiveness "
    "and engagement; 1b intervention design; 1c implementation; 1d safety; 1e measurement; "
    "SA context and product landscape are the two additional streams.",
]

# (header, width in cm)
COLS = [("No.", 0.7), ("Record", 4.6), ("Design", 2.2), ("Country and setting", 2.3),
        ("Sample and population", 2.9), ("Intervention or object", 3.1),
        ("Architecture", 3.5), ("Comparator", 3.1), ("Outcomes or properties reported", 3.4),
        ("RQs and quality flag", 1.9)]


def s(v):
    if v is None:
        return ""
    v = str(v).strip()
    return "" if v in ("None", "nan") else v


def short_authors(a):
    names = [n.strip() for n in re.split(r",\s*|;\s*", a) if n.strip()]
    return a if len(names) <= 3 else ", ".join(names[:3]) + " et al."


def set_cell_margins(table, cm=0.08):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(int(cm * 567)))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def add_field(run, instr):
    for kind, text in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            run._r.append(fc)
        elif text == instr:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {instr} "
            run._r.append(it)
        else:
            t = OxmlElement("w:t")
            t.text = text
            run._r.append(t)


def write_cell(cell, parts, size=BODY_PT):
    """parts: list of (text, bold) segments; '\n' starts a new paragraph."""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for text, bold in parts:
        chunks = text.split("\n")
        for i, chunk in enumerate(chunks):
            if i > 0:
                p = cell.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
            if chunk:
                r = p.add_run(chunk)
                r.bold = bold
                r.font.size = Pt(size)
                r.font.name = FONT


def labelled(items):
    """items: list of (label, value); keeps only items with a value."""
    parts = []
    for label, value in items:
        if not value:
            continue
        if parts:
            parts.append(("\n", False))
        if label:
            parts.append((label + ": ", True))
        parts.append((value, False))
    return parts


def main():
    if OUT.exists():
        sys.exit(f"{OUT.name} already exists; not overwriting. Rename or remove it first.")
    ws = openpyxl.load_workbook(SRC, read_only=True)["Included records"]
    rows = list(ws.iter_rows(values_only=True))
    hdr, data = rows[0], rows[1:]
    ix = {h: i for i, h in enumerate(hdr)}
    g = lambda r, h: s(r[ix[h]])

    def sort_key(r):
        a = g(r, "Authors")
        return (a == "", (a or g(r, "Title")).lower(), g(r, "Year"))
    data = sorted(data, key=sort_key)

    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(1.0))
    sec.top_margin, sec.bottom_margin = Cm(1.2), Cm(1.2)
    sec.header_distance = sec.footer_distance = Cm(0.6)
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(BODY_PT)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    hp = sec.header.paragraphs[0]
    hr = hp.add_run("Rapid evidence review: Supplementary file 1")
    hr.font.size, hr.font.name, hr.italic = Pt(7), FONT, True
    hr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    fp = sec.footer.paragraphs[0]
    fp.alignment = 2
    for text, instr in (("Page ", None), (None, "PAGE"), (" of ", None), (None, "NUMPAGES")):
        r = fp.add_run(text or "")
        r.font.size, r.font.name = Pt(7), FONT
        if instr:
            add_field(r, instr)

    t = doc.add_paragraph()
    tr = t.add_run("Supplementary file 1. Characteristics of the records included in the review")
    tr.bold, tr.font.size, tr.font.name = True, Pt(12), FONT
    t.paragraph_format.space_after = Pt(4)
    for line in INTRO:
        p = doc.add_paragraph()
        r = p.add_run(line)
        r.font.size, r.font.name = Pt(8), FONT
        p.paragraph_format.space_after = Pt(2)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    table = doc.add_table(rows=1, cols=len(COLS))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_margins(table)
    head = table.rows[0]
    repeat_header(head)
    for (name, width), cell in zip(COLS, head.cells):
        cell.width = Cm(width)
        write_cell(cell, [(name, True)], size=7)
        shade(cell, "D9E2F3")

    for n, r in enumerate(data, 1):
        row = table.add_row()
        cant = OxmlElement("w:cantSplit")
        cant.set(qn("w:val"), "true")
        row._tr.get_or_add_trPr().append(cant)
        cells = row.cells
        authors = g(r, "Authors")
        cite = (short_authors(authors) if authors else "") + (f" ({g(r, 'Year')})" if g(r, "Year") else "")
        record = [(cite.strip() + "\n", True)] if cite.strip() else []
        record += [(g(r, "Title"), False)]
        if g(r, "Venue"):
            record += [("\n" + g(r, "Venue"), False)]
        if g(r, "DOI"):
            record += [("\ndoi: " + g(r, "DOI"), False)]
        record += [(f"\nID {g(r, 'Record ID')}; EPPI {g(r, 'EPPI ID')}", False)]

        design = DESIGN.get(g(r, "Study design"), g(r, "Study design")[:1].upper() + g(r, "Study design")[1:])
        flags = "; ".join(f"{k}: {g(r, h)}" for k, h in (("L&MIC", "L&MIC"), ("SSA", "Sub-Saharan Africa"),
                                                          ("South Africa", "South Africa")) if g(r, h))
        ages = "; ".join(f"{k}: {g(r, h)}" for k, h in (("10-24", "Overlaps ages 10-24"),
                                                       ("18-24", "Overlaps ages 18-24"),
                                                       ("mainly 18-24", "Mainly about ages 18-24")) if g(r, h))
        content = [
            [(str(n), False)],
            record,
            labelled([("", design), ("", g(r, "Evidence type"))]),
            labelled([("", g(r, "Country")), ("Setting", g(r, "Setting")), ("", flags)]),
            labelled([("n", g(r, "Sample size")), ("", g(r, "Population (as reported)")), ("Ages", ages)]),
            labelled([("", g(r, "Intervention or object"))]),
            labelled([("", g(r, "Architecture (as extracted)"))]),
            labelled([("", g(r, "Comparator"))]),
            labelled([("", g(r, "Outcomes or properties reported"))]),
            labelled([("RQ", g(r, "Review questions addressed")), ("Quality", g(r, "Minimal quality flag"))]),
        ]
        for (name, width), cell, parts in zip(COLS, cells, content):
            cell.width = Cm(width)
            write_cell(cell, parts)

    tmp = Path(tempfile.mkdtemp()) / "supplementary_file_1.docx"
    doc.save(tmp)
    ps = (f"$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0; "
          f"try {{ $d = $w.Documents.Open('{tmp}', $false, $true, $false); $d.Fields.Update() | Out-Null; "
          f"$d.ExportAsFixedFormat('{OUT}', 17, $false, 0, 0, 1, 1, 0, $true, $true, 1); "
          f"$n = $d.ComputeStatistics(2); $d.Close($false); \"pages: $n\" }} finally {{ $w.Quit() }}")
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(res.stdout.strip() or res.stderr.strip())
    print(f"Records: {len(data)}. Written: {OUT}")


if __name__ == "__main__":
    main()
