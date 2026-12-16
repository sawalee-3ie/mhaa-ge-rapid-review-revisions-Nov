"""Make dataset v8 from v7: set the SSA flag (base.11a) of MXITFJ4G to FALSE.

MXITFJ4G is Hawke et al. 2025b, a Canadian position paper. Its base.11a value was True, but
the supporting quote is the Toronto affiliation, base.2 is CAN and base.10 (L&MIC) is False.
v7 is not changed. A dated row is added to the 'Change log' sheet.
"""
from pathlib import Path

import openpyxl

DS = Path(__file__).resolve().parent.parent / "Dataset"
SRC = DS / "extraction_final-revised-SL_n=321 (6 are linked from 327)_v7_Zhang2025-added.xlsx"
OUT = DS / "extraction_final-revised-SL_n=321 (6 are linked from 327)_v8_MXITFJ4G-SSA-recoded.xlsx"

if OUT.exists():
    raise SystemExit(f"{OUT.name} exists; not overwriting.")

wb = openpyxl.load_workbook(SRC)
ws = wb["baseline"]
hdr = [c.value for c in ws[1]]
c_id, c_val = hdr.index("record_id") + 1, hdr.index("base.11a value") + 1
hits = [r for r in range(2, ws.max_row + 1) if ws.cell(r, c_id).value == "MXITFJ4G"]
assert len(hits) == 1, hits
r = hits[0]
old = ws.cell(r, c_val).value
assert str(old).strip().lower() == "true", old
ws.cell(r, c_val).value = "FALSE"

log = wb["Change log"]
log.append([
    "16 Dec 2026",
    "MXITFJ4G (Hawke et al. 2025b, 'Recommendations for the development of digital conversational "
    "agents for youth with mental health conditions: a position paper', Digital Health) recoded: "
    "base.11a (SSA flag) True -> FALSE. The paper is from Canada (base.2 CAN; base.10 L&MIC flag "
    "False) and the only quote given for the SSA flag is the Toronto affiliation; the two extractors "
    "disagreed (base.11a agree = conflict). The 3.3 R script already overrode this record by hand. "
    "Three other records that the 3.3 script flags as 'Other SSA with no SSA country' were checked "
    "and kept: 3IJ2RMCK (review including Green et al. 2020, Kenya), 9GKQXL2P (review including a "
    "Malawi study), HLTYB6EM (review including studies from Malawi and Egypt). Effect: Other SSA "
    "15 -> 14, HIC/global 240 -> 241. Decision: SP, 16 Dec 2026. v7 is unchanged.",
    "",
])
wb.save(OUT)
print(f"Written {OUT.name}: MXITFJ4G base.11a {old!r} -> 'FALSE'")
