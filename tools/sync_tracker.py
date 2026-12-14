"""Record a tracker item's outcome in BOTH trackers, so they match (README working rule):

  * Report-revision/RR_tracked_revision_log_Nov-24-2026.csv
      Status, "Final response to reviewer", "What was done / why held", Part (A/B)
  * Report-revision/GE_RR_Responses_to_reviewers Nov-24-2026_pending-first.docx
      status line, "Final response to reviewer:" paragraph (the old "Response to reviewer:"
      is relabelled "Draft response (superseded):"), and the entry is moved from
      Part A (pending) to Part B (resolved) or back; Part heading counts are updated.

Default is a dry run that prints what would change. Add --in-place to save both files
(git keeps the previous versions; the script refuses if either file has uncommitted
changes, unless --force).

One item:
    python tools/sync_tracker.py --item 80 --status Applied ^
        --final "Section 4.1 now states ... ." --notes "Revised (tracked) in v20, 30 Nov: ..."
Several items:
    python tools/sync_tracker.py --plan tools/plans/tracker_updates.json [--in-place]
    plan = [{"item": 80, "status": "Applied", "final": "...", "notes": "...", "notes_mode": "append"}]

Status values used in the log: Applied, No change (-> Part B); Applied - partly,
Held - to check/decide (-> Part A).
"""
from __future__ import annotations

import argparse
import copy
import csv
import io
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _docx_common import (NS, XML_SPACE, Package, all_para_ids, fail, find_git, new_hex_id,  # noqa: E402
                          pstyle, q, read_source, REPO_ROOT, visible_text, write_new_file)

CSV_PATH = REPO_ROOT / "Report-revision" / "RR_tracked_revision_log_Nov-24-2026.csv"
DOCX_PATH = REPO_ROOT / "Report-revision" / "GE_RR_Responses_to_reviewers Nov-24-2026_pending-first.docx"
RESOLVED = {"Applied", "No change"}
PENDING = {"Applied - partly", "Held - to check/decide"}
PART_VALUE = {"A": "A - Pending", "B": "B - Resolved"}
P, R, T = q("w:p"), q("w:r"), q("w:t")


def today_label() -> str:
    d = date.today()
    return f"{d.day} {d.strftime('%b')}"


# =========================================================================== CSV

def update_csv(data: bytes, items: list[dict], log: list[str]) -> bytes:
    bom = data.startswith(b"\xef\xbb\xbf")
    text = data.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    fields, rows = reader.fieldnames, list(reader)
    for it in items:
        n = str(it["item"])
        hit = [r for r in rows if r["Tracker #"] == n]
        if len(hit) != 1:
            fail(f"tracker #{n}: {len(hit)} rows in the CSV (expected 1).")
        row = hit[0]
        before = dict(row)
        row["Status"] = it["status"]
        if "final" in it:
            row["Final response to reviewer"] = it["final"]
        if it.get("notes"):
            old = row["What was done / why held"].strip()
            row["What was done / why held"] = (f"{old} {it['notes']}".strip()
                                               if it.get("notes_mode", "append") == "append" and old
                                               else it["notes"])
        row["Part"] = PART_VALUE[it["part"]]
        if row["Part"] != before["Part"]:
            rows.remove(row)
            same = [i for i, r in enumerate(rows) if r["Part"] == row["Part"]]
            pos = next((i for i in same if int(rows[i]["Tracker #"]) > int(n)),
                       (same[-1] + 1) if same else len(rows))
            rows.insert(pos, row)
        changed = [k for k in fields if before[k] != row[k]]
        log.append(f"CSV #{n}: " + (", ".join(f"{k}: {before[k][:60]!r} -> {row[k][:80]!r}" for k in changed)
                                    if changed else "no change"))
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return (b"\xef\xbb\xbf" if bom else b"") + out.getvalue().encode("utf-8")


# =========================================================================== Responses doc

def is_heading(p, levels=("Heading1", "Heading2", "Heading3")) -> bool:
    return p.tag == P and pstyle(p) in levels


class Responses:
    def __init__(self, pkg: Package, log: list[str]):
        self.pkg, self.log = pkg, log
        self.body = pkg.xml("word/document.xml").find("w:body", NS)
        self.para_ids = all_para_ids(pkg)

    def kids(self):
        return list(self.body)

    def part_heading(self, letter):
        for el in self.kids():
            if is_heading(el, ("Heading1",)) and visible_text(el).startswith(f"Part {letter}."):
                return el
        fail(f"'Part {letter}.' heading not found in the Responses doc.")

    def part_of(self, el) -> str | None:
        kids = self.kids()
        ia, ib, i = kids.index(self.part_heading("A")), kids.index(self.part_heading("B")), kids.index(el)
        return "B" if i > ib else ("A" if i > ia else None)

    def entry(self, n):
        kids = self.kids()
        heads = [el for el in kids if is_heading(el, ("Heading3",))
                 and re.match(r"#%d\s*·" % n, visible_text(el).strip())]
        if len(heads) != 1:
            fail(f"tracker #{n}: {len(heads)} entries in the Responses doc (expected 1).")
        i = kids.index(heads[0])
        block = [heads[0]]
        for el in kids[i + 1:]:
            if is_heading(el):
                break
            block.append(el)
        return block

    @staticmethod
    def starts(p, label):
        return p.tag == P and visible_text(p).startswith(label)

    @staticmethod
    def set_label_and_text(p, label, text):
        """Keep the paragraph and its first (label) run; put `text` in the second run."""
        if visible_text(p) == f"{label} {text}":
            return
        for tag, what in (("w:ins", "tracked insertions"), ("w:del", "tracked deletions"),
                          ("w:hyperlink", "hyperlinks"), ("w:fldSimple", "fields")):
            if p.find(".//" + tag, NS) is not None:
                fail(f"the paragraph '{visible_text(p)[:80]}...' contains {what}; rewriting it by script "
                     "could duplicate or lose text. Accept the changes / edit it in Word, then run again.")
        runs = [r for r in p.findall("w:r", NS) if r.find("w:t", NS) is not None]
        label_run = runs[0]
        lt = label_run.findall("w:t", NS)
        lt[0].text = label + " "
        lt[0].set(XML_SPACE, "preserve")
        for extra in lt[1:]:
            label_run.remove(extra)
        if len(runs) > 1:
            body_run = runs[1]
        else:
            body_run = etree.SubElement(p, R)
            label_rpr = label_run.find("w:rPr", NS)
            if label_rpr is not None:
                rpr = copy.deepcopy(label_rpr)
                body_run.append(rpr)
                for tag in ("w:b", "w:bCs", "w:color"):
                    for el in rpr.findall(tag, NS):
                        rpr.remove(el)
        bt = body_run.findall("w:t", NS)
        if not bt:
            bt = [etree.SubElement(body_run, T)]
        bt[0].text = text
        bt[0].set(XML_SPACE, "preserve")
        for extra in bt[1:]:
            body_run.remove(extra)
        for r in runs[2:]:
            p.remove(r)

    def template_final(self):
        for el in self.body.iter(P):
            if visible_text(el).startswith("Final response to reviewer:"):
                return el
        fail("no 'Final response to reviewer:' paragraph found to copy formatting from.")

    def update(self, it, date_label):
        n = it["item"]
        block = self.entry(n)
        status_p = next((p for p in block if self.starts(p, "Status (revision log")), None)
        if status_p is None:
            fail(f"tracker #{n}: no status line in the Responses doc entry.")
        status_text = f"Status (revision log, {date_label}): {it['status']}."
        old_text = visible_text(status_p)
        # second part: the CSV's full "What was done / why held" text, as the original lines were built
        self.set_label_and_text(status_p, status_text, it["_csv_notes"])
        self.log.append(f"DOC #{n}: status line\n      was: {old_text[:200]}\n      now: {visible_text(status_p)[:200]}")

        if "final" in it:
            final_p = next((p for p in block if self.starts(p, "Final response to reviewer:")), None)
            if final_p is None:
                final_p = copy.deepcopy(self.template_final())
                final_p.set(q("w14:paraId"), new_hex_id(self.para_ids, 0x80000000))
                for br in final_p.iter(q("w:lastRenderedPageBreak")):
                    br.getparent().remove(br)
                status_p.addnext(final_p)
                block.insert(block.index(status_p) + 1, final_p)
                self.log.append(f"DOC #{n}: 'Final response to reviewer:' paragraph added")
                for p in block:
                    if self.starts(p, "Response to reviewer:"):
                        for t in p.iter(T):
                            if t.text and t.text.startswith("Response to reviewer:"):
                                t.text = "Draft response (superseded):" + t.text[len("Response to reviewer:"):]
                                self.log.append(f"DOC #{n}: 'Response to reviewer:' relabelled 'Draft response (superseded):'")
                                break
            old_final = visible_text(final_p)
            self.set_label_and_text(final_p, "Final response to reviewer:", it["final"])
            if old_final != visible_text(final_p):
                self.log.append(f"DOC #{n}: final response now: {it['final'][:200]}")

        current = self.part_of(block[0])
        if current != it["part"]:
            self.move(block, it["part"], n)

    def section_of(self, head3):
        kids = self.kids()
        for el in reversed(kids[: kids.index(head3)]):
            if is_heading(el, ("Heading2",)):
                return el
        fail("entry has no section heading above it.")

    def move(self, block, part, n):
        kids = self.kids()
        old_section = self.section_of(block[0])
        sec_name = visible_text(old_section).strip()
        start = self.part_heading(part)
        other = "B" if part == "A" else "A"
        i0 = kids.index(start)
        # end of target part: next Heading1 after it
        i_end = next((i for i in range(i0 + 1, len(kids)) if is_heading(kids[i], ("Heading1",))), len(kids))
        target_sec = next((el for el in kids[i0 + 1: i_end]
                           if is_heading(el, ("Heading2",)) and visible_text(el).strip() == sec_name), None)
        for el in block:
            el.getparent().remove(el)
        kids = self.kids()
        i0 = kids.index(start)
        i_end = next((i for i in range(i0 + 1, len(kids)) if is_heading(kids[i], ("Heading1",))), len(kids))
        if target_sec is None:
            # new section heading, placed by tracker-number order of the existing sections
            target_sec = copy.deepcopy(old_section)
            target_sec.set(q("w14:paraId"), new_hex_id(self.para_ids, 0x80000000))
            secs = [el for el in kids[i0 + 1: i_end] if is_heading(el, ("Heading2",))]
            before = None
            for s in secs:
                nums = self.numbers_in_section(s)
                if nums and min(nums) > n:
                    before = s
                    break
            if before is not None:
                before.addprevious(target_sec)
            else:
                kids[i_end - 1].addnext(target_sec) if i_end > i0 + 1 else start.addnext(target_sec)
            self.log.append(f"DOC #{n}: new section heading '{sec_name}' created in Part {part}")
        # position inside the section by tracker number
        kids = self.kids()
        j = kids.index(target_sec)
        anchor = target_sec
        for el in kids[j + 1:]:
            if is_heading(el, ("Heading1", "Heading2")):
                break
            if is_heading(el, ("Heading3",)):
                m = re.match(r"#(\d+)", visible_text(el).strip())
                if m and int(m.group(1)) > n:
                    break
            anchor = el
        for el in block:
            anchor.addnext(el)
            anchor = el
        self.log.append(f"DOC #{n}: entry moved to Part {part}, section '{sec_name}'")
        # remove the old section heading if it is now empty
        kids = self.kids()
        k = kids.index(old_section)
        nxt = kids[k + 1] if k + 1 < len(kids) else None
        if nxt is None or is_heading(nxt, ("Heading1", "Heading2")):
            old_section.getparent().remove(old_section)
            self.log.append(f"DOC #{n}: empty section heading '{sec_name}' removed from Part {other}")

    def numbers_in_section(self, sec):
        kids = self.kids()
        out = []
        for el in kids[kids.index(sec) + 1:]:
            if is_heading(el, ("Heading1", "Heading2")):
                break
            if is_heading(el, ("Heading3",)):
                m = re.match(r"#(\d+)", visible_text(el).strip())
                if m:
                    out.append(int(m.group(1)))
        return out

    def update_counts(self, report_version, status_counts=None):
        """status_counts: {'Held': n, 'partly': n} for Part A headings that give the breakdown."""
        kids = self.kids()
        for letter in ("A", "B"):
            h = self.part_heading(letter)
            i0 = kids.index(h)
            i_end = next((i for i in range(i0 + 1, len(kids)) if is_heading(kids[i], ("Heading1",))), len(kids))
            count = sum(1 for el in kids[i0 + 1: i_end] if is_heading(el, ("Heading3",)))
            old = visible_text(h)
            new = re.sub(r"\(\d+ items", f"({count} items", old)
            if status_counts and letter == "A":   # e.g. "(51 items: 38 Held and 13 partly Applied)"
                new = re.sub(r"\d+ Held and \d+ partly",
                             f"{status_counts['Held']} Held and {status_counts['partly']} partly", new)
            if report_version:
                new = re.sub(r"\(v\d+\)", f"({report_version})", new)
            if new != old:
                ts = h.findall(".//w:t", NS)
                ts[0].text = new
                for t in ts[1:]:
                    t.text = ""
                self.log.append(f"DOC: '{old}' -> '{new}'")


# =========================================================================== main

def git_dirty(path: Path) -> bool:
    git = find_git()
    if not git:
        return False
    res = subprocess.run([git, "-C", str(REPO_ROOT), "status", "--porcelain", "--", str(path)],
                         capture_output=True, text=True)
    return bool(res.stdout.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", help="JSON list of item updates")
    ap.add_argument("--item", type=int)
    ap.add_argument("--status", choices=sorted(RESOLVED | PENDING))
    ap.add_argument("--final", help="final response to the reviewer (past tense)")
    ap.add_argument("--notes", help="internal note for 'What was done / why held'")
    ap.add_argument("--notes-mode", choices=["append", "replace"], default="append")
    ap.add_argument("--date", help="date shown in the status line (default: today, e.g. '30 Nov')")
    ap.add_argument("--report-version", help="e.g. v20: updates '(v19)' in the Part B heading")
    ap.add_argument("--from-git", metavar="REV", help="read both files as committed at REV")
    ap.add_argument("--in-place", action="store_true", help="save both files (default: dry run)")
    ap.add_argument("--force", action="store_true", help="save even if the files have uncommitted changes")
    ap.add_argument("--csv", help="tracker CSV to use instead of the default")
    ap.add_argument("--docx", help="Responses doc to use instead of the default")
    ap.add_argument("--out-dir", help="save both files as new copies in this folder instead of in place")
    args = ap.parse_args()
    global CSV_PATH, DOCX_PATH
    if args.csv:
        CSV_PATH = Path(args.csv).resolve()
    if args.docx:
        DOCX_PATH = Path(args.docx).resolve()

    if args.plan:
        items = json.loads(Path(args.plan).read_text(encoding="utf-8-sig"))   # -sig: PowerShell adds a BOM
    elif args.item and args.status:
        items = [{"item": args.item, "status": args.status, "notes_mode": args.notes_mode}]
        if args.final is not None:
            items[0]["final"] = args.final
        if args.notes:
            items[0]["notes"] = args.notes
    else:
        ap.error("give --plan, or --item and --status")
    for it in items:
        if it.get("status") not in RESOLVED | PENDING:
            fail(f"tracker #{it.get('item')}: status must be one of {sorted(RESOLVED | PENDING)}")
        it["part"] = "B" if it["status"] in RESOLVED else "A"
        if it["part"] == "B" and not it.get("final"):
            print(f"WARNING: #{it['item']} is resolved but has no 'final' response; the README asks for one.")

    log: list[str] = []
    csv_bytes = update_csv(read_source(CSV_PATH, args.from_git), items, log)
    new_rows = {r["Tracker #"]: r for r in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"), newline=""))}
    for it in items:
        it["_csv_notes"] = new_rows[str(it["item"])]["What was done / why held"]

    pkg = Package(read_source(DOCX_PATH, args.from_git))
    doc = Responses(pkg, log)
    for it in items:
        doc.update(it, args.date or today_label())
    all_rows = list(new_rows.values())
    pending = [r for r in all_rows if r["Part"].startswith("A")]
    doc.update_counts(args.report_version,
                      {"Held": sum(r["Status"].startswith("Held") for r in pending),
                       "partly": sum("partly" in r["Status"] for r in pending)})
    docx_bytes = pkg.to_bytes()

    print("\n".join(log))
    if args.out_dir:
        out_dir = Path(args.out_dir)
        for path, data in ((CSV_PATH, csv_bytes), (DOCX_PATH, docx_bytes)):
            write_new_file(out_dir / path.name, data)
        print(f"\nSaved new copies in {out_dir}")
        return
    if not args.in_place:
        print("\nDry run: nothing saved. Add --in-place to save both files, or --out-dir for new copies.")
        return
    dirty = [p.name for p in (CSV_PATH, DOCX_PATH) if git_dirty(p)]
    if dirty and not args.force:
        fail("uncommitted changes in " + ", ".join(dirty) + ". Commit them first (so this update can be "
             "undone with git), or add --force.")
    for path in (CSV_PATH, DOCX_PATH):           # both writable, or neither is touched
        try:
            with open(path, "r+b"):
                pass
        except PermissionError:
            fail(f"cannot save {path.name}: it is open (Word/Excel) or OneDrive is syncing it. "
                 "Nothing was saved. Close it and run again.")
    for path, data in ((CSV_PATH, csv_bytes), (DOCX_PATH, docx_bytes)):
        path.write_bytes(data)
    print(f"\nSaved {CSV_PATH.name} and {DOCX_PATH.name}. Check the Responses doc in Word, then commit.")


if __name__ == "__main__":
    main()
