"""Build the supplementary file 'Characteristics of included records' (tracker #145).

One row per included record (321), taken from the extraction workbook v8 (v7 with the SSA flag of MXITFJ4G corrected, 16 Dec 2026). Values
are as extracted (LLM-assisted extraction with human verification); nothing is recoded
except splitting the composite fields into columns. Never overwrites an existing file.

    py tools/build_supplementary_characteristics.py
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REPO = Path(__file__).resolve().parent.parent
SRC = glob.glob(str(REPO / "Dataset" / "extraction_final-revised-SL_n=321*v8*.xlsx"))
OUT = REPO / "Report-revision" / "Supplementary file 1 - Characteristics of included records v3 (321 records).xlsx"


def parse_composite(v) -> dict:
    """'key: value | key: value' -> dict. Plain values come back under ''."""
    if v is None or str(v).strip() in ("", "None"):
        return {}
    out = {}
    for part in str(v).split(" | "):
        if ": " in part:
            k, val = part.split(": ", 1)
            out[k.strip()] = val.strip()
        else:
            out[""] = (out.get("", "") + " " + part).strip()
    return out


def clean(v) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    return "" if s in ("None", "none", "NA", "nan") else s


def yes_no(v) -> str:
    s = clean(v).lower()
    return {"true": "Yes", "false": "No"}.get(s, clean(v))


def main():
    if not SRC:
        sys.exit("extraction workbook (v8) not found in Dataset/")
    if OUT.exists():
        sys.exit(f"{OUT.name} already exists; not overwriting.")
    wb = openpyxl.load_workbook(SRC[0], read_only=True, data_only=True)

    def sheet(name):
        rows = list(wb[name].iter_rows(values_only=True))
        hdr = [str(h) for h in rows[0]]
        return {r[0]: dict(zip(hdr, r)) for r in rows[1:] if r[0]}

    base, b1 = sheet("baseline"), sheet("1b")
    index_rows = list(wb["Index"].iter_rows(values_only=True))[1:]
    eppi = {r[0]: r[1] for r in index_rows if r[0]}
    index_year = {r[0]: clean(r[3]) for r in index_rows if r[0]}

    cols = ["Record ID", "EPPI ID", "Authors", "Year", "Title", "Venue", "DOI",
            "Study design", "Evidence type", "Country", "L&MIC", "Sub-Saharan Africa",
            "South Africa", "Setting", "Sample size", "Population (as reported)",
            "Overlaps ages 10-24", "Overlaps ages 18-24", "Mainly about ages 18-24",
            "Intervention or object", "Architecture (as extracted)", "Comparator",
            "Outcomes or properties reported", "Review questions addressed",
            "Minimal quality flag"]
    rows = []
    for rid, r in base.items():
        bib = parse_composite(r.get("base.1 value"))
        pop = parse_composite(r.get("base.5 value"))
        n = parse_composite(r.get("base.4 value"))
        comp = parse_composite((b1.get(rid) or {}).get("1b.13 value"))
        comparator = "; ".join(x for x in (comp.get("comparator_type", ""), comp.get("description", ""), comp.get("", "")) if x)
        sample = n.get("n", n.get("", ""))
        if n.get("n_studies") and clean(n.get("n_studies")):
            sample = (sample + f" ({n['n_studies']} studies)").strip()
        rows.append([
            rid, eppi.get(rid, ""), bib.get("authors", ""), clean(bib.get("year")) or index_year.get(rid, ""), bib.get("title", clean(r.get("title"))),
            bib.get("venue", ""), bib.get("doi", ""),
            clean(r.get("base.6 value")), clean(r.get("base.12 value")), clean(r.get("base.2 value")),
            yes_no(r.get("base.10 value")), yes_no(r.get("base.11a value")), yes_no(r.get("base.11b value")),
            clean(r.get("base.3 value")), clean(sample) if clean(sample) != "None" else "",
            pop.get("as_reported", ""), yes_no(pop.get("maps_10_24")), yes_no(pop.get("maps_18_24")),
            clean(r.get("base.5 focus_18_24")),
            clean(r.get("base.7 value")), clean((b1.get(rid) or {}).get("1b.5 value")), clean(comparator),
            clean(r.get("base.9 value")), clean(r.get("base.8 value")), clean(r.get("base.15 value")),
        ])
    rows.sort(key=lambda x: (x[2].lower(), x[3]))

    out = openpyxl.Workbook()
    ws = out.active
    ws.title = "Included records"
    ws.append(cols)
    for row in rows:
        ws.append(row)
    head_fill = PatternFill("solid", fgColor="D9E2F3")
    for c in ws[1]:
        c.font = Font(bold=True, name="Arial", size=9)
        c.fill = head_fill
        c.alignment = Alignment(wrap_text=True, vertical="top")
    widths = [11, 11, 30, 6, 45, 25, 22, 14, 22, 10, 7, 9, 9, 12, 14, 22, 9, 9, 10, 30, 40, 35, 40, 14, 10]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Arial", size=9)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions

    notes = out.create_sheet("About this file")
    for line in [
        "Supplementary file 1. Characteristics of the 321 records included in the review (327 reports; six reports are linked to another record).",
        "Source: final extraction workbook (" + Path(SRC[0]).name + "), sheets baseline, 1b and Index.",
        "Values are as extracted. Extraction used a two-model LLM pipeline with human verification (Section 2.3); residual errors may remain.",
        "Architecture is the extracted description of how the system was built (field 1b.5); it is not the grouped category used in Table 1.",
        "Comparator (field 1b.13) is blank where the record had no comparison or the field did not apply.",
        "Review questions: 1a effectiveness and engagement; 1b intervention design; 1c implementation; 1d safety; 1e measurement; SA-context and product-landscape are the additional streams.",
        "Minimal quality flag (field base.15) was recorded but not used to weight or exclude evidence (Section 2.4).",
        "Built with tools/build_supplementary_characteristics.py (tracker #145).",
    ]:
        notes.append([line])
    notes.column_dimensions["A"].width = 140
    for c in notes["A"]:
        c.font = Font(name="Arial", size=10)
        c.alignment = Alignment(wrap_text=True)
    out.save(OUT)
    print(f"Written: {OUT} ({len(rows)} records)")


if __name__ == "__main__":
    main()
