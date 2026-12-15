"""Add a NEW item to both trackers (CSV row + Responses-doc entry in Part A), numbered after
the highest existing tracker number. Formatting is copied from an existing Part A entry.

    python tools/add_tracker_item.py --section "Additional questions (outside the reviewer comments)" \
        --reviewer SP --topic "Screening check" --priority High \
        --title "Screening decision for Zhang et al. 2025" --issue "..." --notes "..." [--in-place]

Default is a dry run. --in-place saves both files (refuses if either has uncommitted changes
unless --force, as sync_tracker.py does).
"""
from __future__ import annotations

import argparse
import copy
import csv
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _docx_common import NS, Package, fail, new_hex_id, q, read_source, visible_text  # noqa: E402
import sync_tracker as st  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--section", required=True, help="Heading2 in Part A to file the item under")
    ap.add_argument("--reviewer", required=True)
    ap.add_argument("--topic", required=True)
    ap.add_argument("--priority", default="Medium", choices=["High", "Medium", "Low"])
    ap.add_argument("--title", required=True, help="short description shown in the entry heading")
    ap.add_argument("--issue", required=True, help="what needs checking or deciding")
    ap.add_argument("--notes", required=True, help="internal note (status line and CSV)")
    ap.add_argument("--date", default=st.today_label())
    ap.add_argument("--in-place", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    raw = read_source(st.CSV_PATH)
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    fields, rows = reader.fieldnames, list(reader)
    n = max(int(r["Tracker #"]) for r in rows) + 1
    row = {f: "" for f in fields}
    row.update({"Part": st.PART_VALUE["A"], "Report section": args.section, "Tracker #": str(n),
                "Reviewer": args.reviewer, "Topic": args.topic, "Priority": args.priority,
                "Status": "Held - to check/decide", "What was done / why held": args.notes})
    last_a = max(i for i, r in enumerate(rows) if r["Part"].startswith("A"))
    rows.insert(last_a + 1, row)
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    csv_bytes = (b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + out.getvalue().encode("utf-8")

    pkg = Package(read_source(st.DOCX_PATH))
    log: list[str] = []
    doc = st.Responses(pkg, log)
    kids = doc.kids()
    a_head, b_head = doc.part_heading("A"), doc.part_heading("B")
    ia, ib = kids.index(a_head), kids.index(b_head)
    sec = next((el for el in kids[ia + 1: ib] if st.is_heading(el, ("Heading2",))
                and visible_text(el).strip() == args.section), None)
    if sec is None:
        fail(f"section '{args.section}' not found in Part A of the Responses doc.")
    # template: first Part A entry that has a status line, a Done box and an 'Issue:' or 'Comment:' line
    template = None
    for el in kids[ia + 1: ib]:
        if st.is_heading(el, ("Heading3",)):
            block = doc.entry(int(visible_text(el).split("·")[0].strip().lstrip("#")))
            status = next((p for p in block if doc.starts(p, "Status (revision log")), None)
            done = next((p for p in block if visible_text(p).strip().startswith("☐")), None)
            body = next((p for p in block if doc.starts(p, "Issue:") or doc.starts(p, "Comment:")), None)
            if status is not None and done is not None and body is not None:
                template = (block[0], status, done, body)
                break
    if template is None:
        fail("no Part A entry to copy formatting from.")
    head, status, done, body = (copy.deepcopy(p) for p in template)
    for p in (head, status, done, body):
        if p.get(q("w14:paraId")):
            p.set(q("w14:paraId"), new_hex_id(doc.para_ids, 0x80000000))
    ts = head.findall(".//w:t", NS)
    ts[0].text = f"#{n} · {args.reviewer} · {args.title} · {args.priority} priority"
    for t in ts[1:]:
        t.text = ""
    doc.set_label_and_text(status, f"Status (revision log, {args.date}): Held - to check/decide.", args.notes)
    doc.set_label_and_text(body, "Issue:", args.issue)
    # file it at the end of the section
    j = kids.index(sec)
    anchor = sec
    for el in kids[j + 1:]:
        if st.is_heading(el, ("Heading1", "Heading2")):
            break
        anchor = el
    for p in (head, status, done, body):
        anchor.addnext(p)
        anchor = p
    pending = [r for r in rows if r["Part"].startswith("A")]
    doc.update_counts(None, {"Held": sum(r["Status"].startswith("Held") for r in pending),
                             "partly": sum("partly" in r["Status"] for r in pending)})
    print(f"New item #{n} under '{args.section}' in Part A")
    print("\n".join(log))
    if not args.in_place:
        print("Dry run: nothing saved. Add --in-place to save both files.")
        return
    dirty = [p.name for p in (st.CSV_PATH, st.DOCX_PATH) if st.git_dirty(p)]
    if dirty and not args.force:
        fail("uncommitted changes in " + ", ".join(dirty) + "; commit first or add --force.")
    for path in (st.CSV_PATH, st.DOCX_PATH):
        try:
            with open(path, "r+b"):
                pass
        except PermissionError:
            fail(f"cannot save {path.name}: it is open or syncing. Nothing was saved.")
    st.CSV_PATH.write_bytes(csv_bytes)
    st.DOCX_PATH.write_bytes(pkg.to_bytes())
    print(f"Saved both trackers with new item #{n}.")


if __name__ == "__main__":
    main()
