"""Build Multimedia Appendices 1-3 (.docx) for the JMIR manuscript from the report v19 text dump.

MA1: PRISMA-ScR and PRISMA-S checklists, with locations in the manuscript.
MA2: search strategies (report Annex C).
MA3: data extraction fields (report Annex A; evaluation-protocol cross-references removed).
Never overwrites. Usage: python build_appendices.py <v19_dump.md> <out.docx>
"""
import re, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DUMP, OUT = map(Path, sys.argv[1:3])
if OUT.exists():
    sys.exit(f"ERROR: {OUT} exists (never overwrite).")
L = DUMP.read_text(encoding="utf-8").splitlines()

doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(s, side, Inches(1))
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for lvl in (1, 2):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Times New Roman"; h.font.bold = True
    h.font.size = Pt(14 if lvl == 1 else 12); h.font.color.rgb = None
    rf = h.element.rPr.rFonts
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Times New Roman")

def shade(cell):
    tcPr = cell._tc.get_or_add_tcPr(); e = OxmlElement("w:shd")
    e.set(qn("w:val"), "clear"); e.set(qn("w:color"), "auto"); e.set(qn("w:fill"), "D9D9D9"); tcPr.append(e)

def table(rows, size=9):
    t = doc.add_table(rows=0, cols=len(rows[0])); t.style = "Table Grid"
    for i, r in enumerate(rows):
        cells = t.add_row().cells
        for j, c in enumerate(r):
            p = cells[j].paragraphs[0]; run = p.add_run(c); run.font.size = Pt(size); run.bold = (i == 0)
            if i == 0:
                shade(cells[j])
    doc.add_paragraph()

# ---------------- MA1
doc.add_heading("Multimedia Appendix 1. PRISMA-ScR and PRISMA-S checklists", 1)
doc.add_paragraph("The review is a rapid evidence review with a descriptive synthesis. It is reported against the PRISMA extension for scoping reviews (PRISMA-ScR; Tricco et al 2018) and PRISMA-S (Rethlefsen et al 2021). Locations refer to the headings of the manuscript.")
scr = [
    ("Section", "Item", "PRISMA-ScR checklist item (abbreviated)", "Location in manuscript"),
    ("Title", "1", "Identify the report as a scoping review.", "Title (identified as a rapid evidence review)"),
    ("Abstract", "2", "Structured summary.", "Abstract"),
    ("Rationale", "3", "Rationale in the context of what is already known.", "Introduction: Background"),
    ("Objectives", "4", "Questions and objectives with key elements.", "Introduction: Objectives"),
    ("Protocol and registration", "5", "Whether a protocol exists, where it can be accessed, and registration.", "Methods: Study Design and Protocol (protocol not registered)"),
    ("Eligibility criteria", "6", "Characteristics of sources used as eligibility criteria, with rationale.", "Methods: Eligibility Criteria; Table 1"),
    ("Information sources", "7", "All information sources and the date of the most recent search.", "Methods: Information Sources and Search"),
    ("Search", "8", "Full search strategy for at least 1 database.", "Multimedia Appendix 2"),
    ("Selection of sources of evidence", "9", "Process for selecting sources of evidence.", "Methods: Selection of Sources of Evidence"),
    ("Data charting process", "10", "Methods of charting data.", "Methods: Data Charting; Use of Generative AI"),
    ("Data items", "11", "Variables for which data were sought.", "Multimedia Appendix 3"),
    ("Critical appraisal of individual sources", "12", "Rationale and methods for critical appraisal, if done.", "Not done; Methods: Synthesis (minimal quality flag recorded, not used)"),
    ("Synthesis of results", "13", "Methods of handling and summarizing the data.", "Methods: Synthesis"),
    ("Selection of sources of evidence", "14", "Numbers screened, assessed, and included, with reasons for exclusion.", "Results: Search and Selection; Figure 1"),
    ("Characteristics of sources of evidence", "15", "Characteristics of each source, with citations.", "Results: Characteristics of the Included Evidence; Table 2; Multimedia Appendix 4"),
    ("Critical appraisal within sources", "16", "Data on critical appraisal, if done.", "Not applicable"),
    ("Results of individual sources", "17", "Relevant data for each source.", "Results, by review question; Table 3; Multimedia Appendix 4"),
    ("Synthesis of results", "18", "Summary of charting results.", "Results; Figures 2-6"),
    ("Summary of evidence", "19", "Main results linked to the review questions.", "Discussion: Principal Findings"),
    ("Limitations", "20", "Limitations of the review process.", "Discussion: Strengths and Limitations"),
    ("Conclusions", "21", "General interpretation and implications.", "Discussion: Implications for Design and Evaluation; Conclusions"),
    ("Funding", "22", "Funding of included sources and of the review, and role of funders.", "Funding (funder role: to confirm); Table 2 (sponsor of included records)"),
]
table(scr)
pss = [
    ("Item", "PRISMA-S checklist item (abbreviated)", "Location in manuscript"),
    ("1 Database name", "Name each database and platform.", "Methods: Information Sources and Search"),
    ("2 Multi-database searching", "Platform and databases searched together.", "Methods: Information Sources and Search (Ovid)"),
    ("3 Study registries", "Registries searched.", "None searched"),
    ("4 Online resources and browsing", "Websites and other sources searched or browsed.", "Methods: Information Sources and Search; Multimedia Appendix 2"),
    ("5 Citation searching", "Cited or citing references examined.", "Not done (protocol deviation; Strengths and Limitations)"),
    ("6 Contacts", "Contacts with authors or experts.", "None"),
    ("7 Other methods", "Other information sources or methods.", "None"),
    ("8 Full search strategies", "Search strategies for each source, as run.", "Multimedia Appendix 2"),
    ("9 Limits and restrictions", "Limits applied, with justification.", "Methods: Information Sources and Search (2015 onward; no language limit in the search)"),
    ("10 Search filters", "Published search filters used.", "None"),
    ("11 Prior work", "Search strategies reused from other reviews.", "None"),
    ("12 Updates", "Methods to update the search.", "No update search"),
    ("13 Dates of searches", "Date of the last search for each strategy.", "Methods: Information Sources and Search; Multimedia Appendix 2"),
    ("14 Peer review", "Search peer review process.", "Not reported"),
    ("15 Total records", "Records from each source.", "Results: Search and Selection; Figure 1; Multimedia Appendix 2"),
    ("16 Deduplication", "Deduplication process and software.", "Methods: Selection of Sources of Evidence (EPPI-Reviewer)"),
]
table(pss)
doc.add_paragraph("References: Tricco AC, et al. PRISMA extension for scoping reviews (PRISMA-ScR): checklist and explanation. Ann Intern Med 2018;169(7):467-473. Rethlefsen ML, et al. PRISMA-S: an extension to the PRISMA statement for reporting literature searches in systematic reviews. Syst Rev 2021;10(1):39.")
doc.add_page_break()

# ---------------- MA2
doc.add_heading("Multimedia Appendix 2. Search strategies", 1)
a = next(i for i, l in enumerate(L) if l.startswith("## Annex C"))
b = next(i for i, l in enumerate(L) if l.startswith("# FOOTNOTES"))
for l in L[a + 1:b]:
    if not l.strip():
        continue
    p = doc.add_paragraph()
    if re.match(r"^(Ovid|Cochrane Library|Epistemonikos|Grey literature)", l):
        p.add_run(l).bold = True
    else:
        r = p.add_run(l); r.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(3)
doc.add_page_break()

# ---------------- MA3
doc.add_heading("Multimedia Appendix 3. Data extraction fields", 1)
doc.add_paragraph("Baseline fields were extracted for every included record. Thematic fields were extracted for the review questions that each record addressed.")
a = next(i for i, l in enumerate(L) if l.startswith("## Annex A"))
b = next(i for i, l in enumerate(L) if l.startswith("## Annex B"))
block = L[a:b]

def clean(c):
    c = re.sub(r"\s*\((?:Eval|RR)\s*§[^)]*\)", "", c)
    c = re.sub(r"[^.;]*\b(?:Eval|evaluation protocol|MHAA)\b[^.;]*[.;]?", "", c).strip()
    return c

base = []
them = []
cur = None
for l in block:
    if l.startswith("Table A1"):
        cur = "base"; continue
    if l.startswith("Table A") and not l.startswith("Table A1"):
        cur = "them"; continue
    if l.startswith("| ") and cur:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if cur == "base" and len(cells) >= 4:
            base.append([cells[0], cells[1], cells[2], clean(cells[3])])
        elif cur == "them" and len(cells) >= 2:
            them.append([cells[0], clean(cells[1])])
doc.add_heading("Baseline fields", 2)
table(base)
doc.add_heading("Thematic fields by review question", 2)
seen = set(); rows = []
for r in them:
    if tuple(r) in seen:
        continue
    seen.add(tuple(r)); rows.append(r)
table(rows)
leftover = [r for r in base + rows if re.search(r"MHAA|Eval", " ".join(r))]
doc.save(OUT)
print("saved", OUT, "| baseline rows", len(base), "| thematic rows", len(rows), "| rows still mentioning MHAA/Eval:", len(leftover))
for r in leftover:
    print("   ", r)
