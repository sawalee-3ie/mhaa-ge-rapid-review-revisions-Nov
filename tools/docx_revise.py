"""Apply tracked edits and comment-thread replies to the report, the way the SL revisions were made.

Reads an edit plan (JSON), applies it to a copy of the current report and saves the
result as the NEXT version (v19 -> v20). The source file is never changed.

    python tools/docx_revise.py tools/plans/my_plan.json --dry-run
    python tools/docx_revise.py tools/plans/my_plan.json
    python tools/docx_revise.py tools/plans/my_plan.json --from-git HEAD   # if the .docx is locked

Plan format (see tools/plans/example_plan.json):

{
  "source": "Report-revision/GE-Rapid_review-Nov 2026 SL_tracked revisions v19.docx",
  "output": null,                 // optional; default = next version number, same folder
  "author": "SP", "initials": "SP",   // default SP; earlier versions (v8-v19) used SL
  "date": null,                   // optional ISO time for the revisions; default = now (UTC)
  "edits": [
    {"op": "replace", "find": "old words", "with": "new words",
     "context": "a longer phrase containing the old words", "tracker": 80},
    {"op": "insert",  "anchor": "existing words", "position": "after", "text": " added words"},
    {"op": "delete",  "find": "words to delete", "context": "..."},
    {"op": "insert_paragraph", "after": "text in the paragraph above", "text": "New paragraph."},
    {"op": "delete_paragraph", "find": "start of the paragraph"},
    {"op": "insert_table", "after": "...", "format_from": "text in an existing table cell",
     "widths": [1700, 4000, 3966], "header": ["A", "B", "C"], "rows": [["a", "b", "c"]]},
    {"op": "reply",   "thread": "text from any comment in the thread", "text": "Changed to X. (#80)"},
    {"op": "reply",   "tracker": 80, "text": "...", "resolve": true},
    {"op": "resolve", "thread": "text from any comment in the thread"}
  ]
}

Matching works on the text Word shows with tracked changes accepted: deleted text is
ignored, earlier insertions count. Curly and straight quotes match each other, as do
non-breaking and normal spaces. "find"/"context" must identify exactly one place in the
document body (or give "occurrence": N, counted from the start of the document).
Text boxes (e.g. the Figure 1 PRISMA boxes), field results (TOC, cross-references) and
headers/footers/footnotes are not edited: change those in Word.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _docx_common import (NS, XML_SPACE, Package, all_para_ids, fail, has_ancestor,  # noqa: E402
                          new_hex_id, next_version_path, owner_paragraph, q, read_source,
                          resolve_repo_path, utc_now, visible_text, write_new_file)

P, R, T, DELTEXT = q("w:p"), q("w:r"), q("w:t"), q("w:delText")
INS, DEL, RPR, PPR = q("w:ins"), q("w:del"), q("w:rPr"), q("w:pPr")
HYPERLINK, FLDCHAR = q("w:hyperlink"), q("w:fldChar")
WID, WAUTHOR, WDATE = q("w:id"), q("w:author"), q("w:date")
EDIT_CONTAINERS = {INS, HYPERLINK}           # a run may sit in these and still be edited
PLACEHOLDER = "￼"                       # tabs, breaks, images: matched text may not span them

QUOTES = str.maketrans({"‘": "'", "’": "'", "‚": "'", "′": "'",
                        "“": '"', "”": '"', "„": '"', "″": '"',
                        " ": " ", " ": " "})


def norm(s: str) -> str:
    return s.translate(QUOTES)          # 1:1 character map, so offsets are unchanged


class EditError(Exception):
    pass


# =========================================================================== report editor

class Reviser:
    def __init__(self, pkg: Package, author: str, initials: str, date: str):
        self.pkg, self.author, self.initials, self.date = pkg, author, initials, date
        self.doc = pkg.xml("word/document.xml")
        self.body = self.doc.find("w:body", NS)
        ids = [int(v) for v in self.doc.xpath("//@w:id", namespaces=NS) if v.lstrip("-").isdigit()]
        self._next_id = max(ids + [0]) + 1
        self.para_ids = all_para_ids(pkg)
        self.my_ids: set[str] = set()          # ids of revisions made in this run
        self.my_para_marks: set[str] = set()   # ids of inserted paragraph marks
        self.report: list[str] = []
        self.new_comment_ids: list[str] = []

    # ------------------------------------------------------------------ helpers
    def rev_id(self) -> str:
        v = str(self._next_id)
        self._next_id += 1
        return v

    def rev(self, tag: str, mine: bool = True) -> etree._Element:
        el = etree.Element(tag)
        i = self.rev_id()
        el.set(WID, i)
        el.set(WAUTHOR, self.author)
        el.set(WDATE, self.date)
        if mine:
            self.my_ids.add(i)
        return el

    def paragraphs(self):
        for p in self.body.iter(P):
            if has_ancestor(p, {q("mc:Fallback")}):
                continue                       # duplicate copy of a text box
            yield p

    @staticmethod
    def pieces(p):
        """(run, text, editable) for each visible run child, in order."""
        out, fields = [], []
        for r in p.iter(R):
            if owner_paragraph(r) is not p or has_ancestor(r, {DEL, q("w:moveFrom")}, stop=p):
                continue
            chain_ok, cur = True, r.getparent()
            while cur is not p:
                if cur.tag not in EDIT_CONTAINERS:
                    chain_ok = False
                cur = cur.getparent()
            for child in r:
                tag = child.tag
                if tag == RPR:
                    continue
                if tag == FLDCHAR:
                    kind = child.get(q("w:fldCharType"))
                    if kind == "begin":
                        fields.append("instr")
                    elif kind == "separate" and fields:
                        fields[-1] = "result"
                    elif kind == "end" and fields:
                        fields.pop()
                elif tag == T:
                    out.append((r, child, child.text or "", chain_ok and not fields))
                elif tag in (q("w:tab"), q("w:br"), q("w:cr"), q("w:drawing"), q("w:pict"),
                             q("w:footnoteReference"), q("w:endnoteReference"), q("w:sym"),
                             q("w:object"), q("w:noBreakHyphen")):
                    out.append((r, child, PLACEHOLDER, False))
        return out

    def ptext(self, p) -> str:
        return "".join(t for _, _, t, _ in self.pieces(p))

    def locate(self, needle: str, occurrence: int | None, what: str):
        """Return (paragraph, start, end) for the unique match of `needle`."""
        n = norm(needle)
        hits = []
        for p in self.paragraphs():
            text = norm(self.ptext(p))
            start = text.find(n)
            while start != -1:
                hits.append((p, start, start + len(n)))
                start = text.find(n, start + 1)
        if not hits:
            raise EditError(f"{what} not found: {needle!r}" + self._hint(needle))
        if occurrence:
            if occurrence > len(hits):
                raise EditError(f"{what} occurs {len(hits)} time(s); occurrence {occurrence} requested.")
            return hits[occurrence - 1]
        if len(hits) > 1:
            previews = "\n".join("    - ..." + self.ptext(h[0])[max(0, h[1] - 40): h[2] + 40] + "..."
                                 for h in hits[:5])
            raise EditError(f"{what} occurs {len(hits)} times; add a longer 'context' or "
                            f"'occurrence': N.\n{previews}")
        return hits[0]

    def _hint(self, needle: str) -> str:
        squash = lambda s: re.sub(r"\s+", " ", norm(s)).lower()
        n = squash(needle)
        for p in self.paragraphs():
            t = self.ptext(p)
            if n in squash(t):
                return ("\n    A match ignoring case/spacing exists in: ..." + t[:200] + "...")
        probe = squash(needle)[:25]
        for p in self.paragraphs():
            t = self.ptext(p)
            i = squash(t).find(probe)
            if probe and i != -1:
                return f"\n    The start of it appears in: ...{t[max(0, i - 20): i + 160]}..."
        return ("\n    (Matching uses the text with tracked changes accepted; deleted text is ignored. "
                "Text in text boxes, headers and footnotes is not searched.)")

    def find_range(self, edit: dict, key: str):
        needle = edit[key]
        ctx = edit.get("context")
        if ctx:
            if norm(needle) not in norm(ctx):
                raise EditError(f"'{key}' text is not inside 'context'.")
            p, cs, _ = self.locate(ctx, edit.get("occurrence"), "context")
            inner = norm(ctx).find(norm(needle))
            if norm(ctx).find(norm(needle), inner + 1) != -1:
                raise EditError(f"'{key}' occurs more than once inside 'context'; make the context "
                                "end right after it.")
            return p, cs + inner, cs + inner + len(needle)
        return self.locate(needle, edit.get("occurrence"), key)

    # ------------------------------------------------------------------ run surgery
    @staticmethod
    def explode_runs(p):
        """Give every run a single content child, so a text run can be split cleanly."""
        for r in list(p.iter(R)):
            if owner_paragraph(r) is not p:
                continue
            rpr = r.find(RPR)
            content = [c for c in r if c.tag != RPR]
            prev = r
            for child in content[1:]:
                nr = etree.Element(R, attrib=dict(r.attrib))
                if rpr is not None:
                    nr.append(copy.deepcopy(rpr))
                nr.append(child)
                prev.addnext(nr)
                prev = nr

    def split_at(self, p, offset: int):
        pos = 0
        for r, t, text, _ in self.pieces(p):
            end = pos + len(text)
            if pos < offset < end:
                if t.tag != T:
                    raise EditError("cannot split inside a tab/image/break.")
                cut = offset - pos
                nr = etree.Element(R, attrib=dict(r.attrib))
                rpr = r.find(RPR)
                if rpr is not None:
                    nr.append(copy.deepcopy(rpr))
                nt = etree.SubElement(nr, T)
                nt.text = text[cut:]
                nt.set(XML_SPACE, "preserve")
                t.text = text[:cut]
                t.set(XML_SPACE, "preserve")
                r.addnext(nr)
                return
            pos = end

    def runs_between(self, p, start: int, end: int):
        """Runs fully inside [start, end), plus the visible run just before/after the range."""
        pos, inside, before, after = 0, [], None, None
        for r, t, text, ok in self.pieces(p):
            s, e = pos, pos + len(text)
            if e <= start and text:
                before = r
            elif s >= end and after is None and text:
                after = r
            elif s >= start and e <= end and text:
                inside.append((r, t, ok))
            pos = e
        return inside, before, after

    @staticmethod
    def clean_rpr(rpr):
        if rpr is None:
            return None
        rpr = copy.deepcopy(rpr)
        for child in list(rpr):
            if child.tag in (INS, DEL, q("w:rPrChange")):
                rpr.remove(child)
            elif child.tag == q("w:rStyle") and child.get(q("w:val")) == "CommentReference":
                rpr.remove(child)
        return rpr

    def make_ins(self, text: str, rpr_src) -> etree._Element:
        if "\n" in text:
            raise EditError("new text may not contain line breaks; use insert_paragraph.")
        ins = self.rev(INS)
        r = etree.SubElement(ins, R)
        rpr = self.clean_rpr(rpr_src.find(RPR) if rpr_src is not None else None)
        if rpr is not None and len(rpr):
            r.append(rpr)
        for i, chunk in enumerate(text.split("\t")):
            if i:
                etree.SubElement(r, q("w:tab"))
            if chunk:
                t = etree.SubElement(r, T)
                t.text = chunk
                t.set(XML_SPACE, "preserve")
        return ins

    def place_after(self, ref, new):
        parent = ref.getparent()
        while parent.tag == INS:                 # no insertion inside another insertion: split it
            following = list(ref.itersiblings())
            if following:
                clone = etree.Element(INS, attrib=dict(parent.attrib))
                clone.set(WID, self.rev_id())
                for f in following:
                    clone.append(f)
                parent.addnext(clone)
            ref, parent = parent, parent.getparent()
        ref.addnext(new)

    def place_before(self, ref, new):
        parent = ref.getparent()
        while parent.tag == INS:
            preceding = list(ref.itersiblings(preceding=True))
            if preceding:
                moving = [ref] + list(ref.itersiblings())
                clone = etree.Element(INS, attrib=dict(parent.attrib))
                clone.set(WID, self.rev_id())
                for f in moving:
                    clone.append(f)
                parent.addnext(clone)
                ref = clone
            else:
                ref = parent
            parent = ref.getparent()
        ref.addprevious(new)

    def delete_runs(self, runs):
        last_wrap = None
        for r, t, ok in runs:
            if not ok:
                raise EditError("the text runs through a field (e.g. a cross-reference or TOC entry), "
                                "a tab/image/break, or a content control; edit it in Word.")
            t.tag = DELTEXT
            t.set(XML_SPACE, "preserve")
            prev = r.getprevious()
            if last_wrap is not None and prev is last_wrap:
                last_wrap.append(r)
            else:
                wrap = self.rev(DEL)
                r.addprevious(wrap)
                wrap.append(r)
                last_wrap = wrap
        return last_wrap

    def check_editable_paragraph(self, p):
        if has_ancestor(p, {q("w:txbxContent")}):
            raise EditError("the text is in a text box (e.g. Figure 1); edit it in Word.")

    # ------------------------------------------------------------------ operations
    def op_replace(self, e, delete_only=False):
        p, s, end = self.find_range(e, "find")
        self.check_editable_paragraph(p)
        before_text = self.ptext(p)
        self.explode_runs(p)
        self.split_at(p, s)
        self.split_at(p, end)
        runs, _, _ = self.runs_between(p, s, end)
        if not runs:
            raise EditError("nothing to change at the matched place.")
        first_run = runs[0][0]
        last_wrap = self.delete_runs(runs)
        if not delete_only:
            if e.get("with", "") == "":
                raise EditError("'with' is empty; use op 'delete' to delete text.")
            self.place_after(last_wrap, self.make_ins(e["with"], first_run))
        self.log(e, before_text, self.ptext(p))

    def op_replace_textbox(self, e):
        """Tracked replacement inside a text box, in every copy of it (drawing and fallback).

        {"op": "replace_textbox", "box": "text that identifies the box", "find": "(n = 320)",
         "with": "(n = 321)"}. "find" must occur once in each matching box. Only run text is
        changed; drawing attributes (e.g. o:gfxdata) are not touched.
        """
        boxes = []
        for tx in self.body.iter(q("w:txbxContent")):
            text = "".join(self.ptext(p) for p in tx.iter(P))
            if norm(e["box"]) in norm(text):
                boxes.append(tx)
        if not boxes:
            raise EditError(f"no text box contains {e['box']!r}.")
        for tx in boxes:
            hits = []
            for p in tx.iter(P):
                t = norm(self.ptext(p))
                i = t.find(norm(e["find"]))
                while i != -1:
                    hits.append((p, i))
                    i = t.find(norm(e["find"]), i + 1)
            if len(hits) != 1:
                raise EditError(f"{e['find']!r} occurs {len(hits)} time(s) in a box with {e['box']!r}.")
            p, s = hits[0]
            end = s + len(e["find"])
            before_text = self.ptext(p)
            self.explode_runs(p)
            self.split_at(p, s)
            self.split_at(p, end)
            runs, _, _ = self.runs_between(p, s, end)
            if not runs:
                raise EditError("nothing to change at the matched place.")
            first_run = runs[0][0]
            last_wrap = self.delete_runs(runs)
            self.place_after(last_wrap, self.make_ins(e["with"], first_run))
            self.log(e, before_text, self.ptext(p))

    def op_replace_cell(self, e):
        """Tracked replacement of a whole table-cell value, chosen by row label and column.

        {"op": "replace_cell", "row": "RQ 1a. Effectiveness & engagement", "col": 3,
         "find": "52", "with": "53"}. "row" must identify exactly one table row; "col" counts
        from 0; the cell must contain exactly one paragraph whose text is "find".
        """
        rows = [tr for tr in self.body.iter(q("w:tr"))
                if norm(e["row"]) in norm("".join(self.ptext(p) for p in tr.iter(P)))]
        if len(rows) != 1:
            raise EditError(f"row {e['row']!r} matches {len(rows)} table rows.")
        tcs = rows[0].findall(q("w:tc"))
        if e["col"] >= len(tcs):
            raise EditError(f"row has {len(tcs)} cells; col {e['col']} requested.")
        hits = [p for p in tcs[e["col"]].iter(P) if norm(self.ptext(p)).strip() == norm(e["find"])]
        if len(hits) != 1:
            raise EditError(f"cell text is not {e['find']!r}.")
        p = hits[0]
        text = norm(self.ptext(p))
        s = text.find(norm(e["find"]))
        end = s + len(e["find"])
        before_text = self.ptext(p)
        self.explode_runs(p)
        self.split_at(p, s)
        self.split_at(p, end)
        runs, _, _ = self.runs_between(p, s, end)
        first_run = runs[0][0]
        last_wrap = self.delete_runs(runs)
        self.place_after(last_wrap, self.make_ins(e["with"], first_run))
        self.log(e, before_text, self.ptext(p))

    def op_delete_paragraph(self, e):
        """Delete a whole paragraph (text and paragraph mark) as one tracked deletion."""
        p, _, _ = self.locate(e["find"], e.get("occurrence"), "find")
        self.check_editable_paragraph(p)
        if has_ancestor(p, {q("w:tbl")}):
            raise EditError("delete_paragraph does not work inside tables.")
        before_text = self.ptext(p)
        self.explode_runs(p)
        runs, _, _ = self.runs_between(p, 0, len(before_text))
        if runs:
            self.delete_runs(runs)
        ppr = p.find(PPR)
        if ppr is None:
            ppr = etree.Element(PPR)
            p.insert(0, ppr)
        prpr = ppr.find(RPR)
        if prpr is None:
            prpr = etree.SubElement(ppr, RPR)
        if prpr.find(INS) is not None or prpr.find(DEL) is not None:
            raise EditError("the paragraph mark already has a tracked change; delete it in Word.")
        prpr.insert(0, self.rev(DEL))
        self.log(e, before_text, "(paragraph deleted)")

    def op_insert_table(self, e):
        """Insert a tracked table after a paragraph. Rows and paragraph marks are marked as inserted.

        {"op": "insert_table", "after": "text of the paragraph above", "format_from": "text in a cell
         of an existing table (its table properties are copied)", "widths": [1700, 4000, 3966],
         "header": ["A", "B", "C"], "header_fill": "D9E2F3", "rows": [["a", "b", "c"], ...]}
        """
        anchor, _, _ = self.locate(e["after"], e.get("occurrence"), "after")
        self.check_editable_paragraph(anchor)
        if has_ancestor(anchor, {q("w:tbl")}):
            raise EditError("the anchor paragraph is inside a table.")
        src_p, _, _ = self.locate(e["format_from"], None, "format_from")
        src_tbl = src_p
        while src_tbl is not None and src_tbl.tag != q("w:tbl"):
            src_tbl = src_tbl.getparent()
        if src_tbl is None:
            raise EditError("'format_from' text is not inside a table.")
        widths = [int(w) for w in e["widths"]]
        rows = ([e["header"]] if e.get("header") else []) + e["rows"]
        if any(len(r) != len(widths) for r in rows):
            raise EditError("every row needs one cell per width.")
        src_run = next((r for r, _, t, _ in self.pieces(src_p) if t and t != PLACEHOLDER), None)
        tbl = etree.Element(q("w:tbl"))
        tblpr = copy.deepcopy(src_tbl.find("w:tblPr", NS))
        for el in tblpr.findall("w:tblPrChange", NS):
            tblpr.remove(el)
        tw = tblpr.find("w:tblW", NS)
        if tw is not None:
            tw.set(q("w:w"), str(sum(widths)))
            tw.set(q("w:type"), "dxa")
        tbl.append(tblpr)
        grid = etree.SubElement(tbl, q("w:tblGrid"))
        for w in widths:
            etree.SubElement(grid, q("w:gridCol")).set(q("w:w"), str(w))
        for ri, cells in enumerate(rows):
            is_header = bool(e.get("header")) and ri == 0
            tr = etree.SubElement(tbl, q("w:tr"))
            trpr = etree.SubElement(tr, q("w:trPr"))
            if is_header:
                etree.SubElement(trpr, q("w:tblHeader"))
            mark = self.rev(INS)
            self.my_para_marks.add(mark.get(WID))
            trpr.append(mark)
            for w, text in zip(widths, cells):
                tc = etree.SubElement(tr, q("w:tc"))
                tcpr = etree.SubElement(tc, q("w:tcPr"))
                tcw = etree.SubElement(tcpr, q("w:tcW"))
                tcw.set(q("w:w"), str(w))
                tcw.set(q("w:type"), "dxa")
                if is_header and e.get("header_fill"):
                    shd = etree.SubElement(tcpr, q("w:shd"))
                    shd.set(q("w:val"), "clear")
                    shd.set(q("w:color"), "auto")
                    shd.set(q("w:fill"), e["header_fill"])
                p = etree.SubElement(tc, P)
                p.set(q("w14:paraId"), new_hex_id(self.para_ids, 0x80000000))
                p.set(q("w14:textId"), "77777777")
                ppr = etree.SubElement(p, PPR)
                prpr = etree.SubElement(ppr, RPR)
                pm = self.rev(INS)
                self.my_para_marks.add(pm.get(WID))
                prpr.append(pm)
                ins = self.make_ins(text, src_run)
                run = ins.find(R)
                self._set_bold(run, is_header)
                if not is_header:                   # override table-style bold (e.g. first column)
                    rpr = run.find(RPR)
                    pos = sum(1 for c in rpr if c.tag in (q("w:rStyle"), q("w:rFonts")))
                    for tag in ("w:bCs", "w:b"):
                        off = etree.Element(q(tag))
                        off.set(q("w:val"), "0")
                        rpr.insert(pos, off)
                p.append(ins)
        self.place_table_after(anchor, tbl)
        self.log(e, f"(new table after: ...{self.ptext(anchor)[:100]}...)",
                 " / ".join(" | ".join(c[:30] for c in r) for r in rows)[:700])

    @staticmethod
    def place_table_after(anchor, tbl):
        anchor.addnext(tbl)

    def op_insert(self, e):
        p, s, end = self.find_range(e, "anchor")
        self.check_editable_paragraph(p)
        before_text = self.ptext(p)
        position = e.get("position", "after")
        if position not in ("after", "before"):
            raise EditError("position must be 'after' or 'before'.")
        offset = end if position == "after" else s
        self.explode_runs(p)
        self.split_at(p, offset)
        _, prev_run, _ = self.runs_between(p, offset, offset)
        _, _, next_run = self.runs_between(p, offset, offset)
        fmt = prev_run if position == "after" else (next_run if next_run is not None else prev_run)
        new = self.make_ins(e["text"], fmt)
        if prev_run is not None:
            self.place_after(prev_run, new)
        elif next_run is not None:
            self.place_before(next_run, new)
        else:
            raise EditError("could not find a place to insert.")
        self.log(e, before_text, self.ptext(p))

    def op_insert_paragraph(self, e):
        key = "after" if "after" in e else "before"
        if key not in e:
            raise EditError("insert_paragraph needs 'after' or 'before' (text in the neighbouring paragraph).")
        anchor, _, _ = self.locate(e[key], e.get("occurrence"), key)
        self.check_editable_paragraph(anchor)
        new_p = etree.Element(P)
        new_p.set(q("w14:paraId"), new_hex_id(self.para_ids, 0x80000000))
        new_p.set(q("w14:textId"), "77777777")
        fmt_src = anchor
        if e.get("ppr_from"):                      # copy paragraph formatting from another paragraph
            fmt_src, _, _ = self.locate(e["ppr_from"], e.get("ppr_from_occurrence"), "ppr_from")
        ppr = fmt_src.find(PPR)
        ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(PPR)
        for tag in ("w:sectPr", "w:pPrChange"):
            for el in ppr.findall(tag, NS):
                ppr.remove(el)
        if e.get("style"):
            ps = ppr.find("w:pStyle", NS)
            if ps is None:
                ps = etree.Element(q("w:pStyle"))
                ppr.insert(0, ps)
            ps.set(q("w:val"), e["style"])
        if e.get("keep_numbering") is False:
            for el in ppr.findall("w:numPr", NS):
                ppr.remove(el)
        if e.get("ilvl") is not None:              # list level (0 = top, 1 = sub-bullet)
            lvl = ppr.find("w:numPr/w:ilvl", NS)
            if lvl is None:
                raise EditError("'ilvl' given but the paragraph is not a list item.")
            lvl.set(q("w:val"), str(int(e["ilvl"])))
        prpr = ppr.find("w:rPr", NS)
        if prpr is None:
            prpr = etree.SubElement(ppr, RPR)
        for el in list(prpr):
            if el.tag in (INS, DEL, q("w:rPrChange")):
                prpr.remove(el)
        mark = self.rev(INS)
        self.my_para_marks.add(mark.get(WID))
        prpr.insert(0, mark)
        new_p.append(ppr)
        runs = [r for r, _, text, _ in self.pieces(fmt_src) if text and text != PLACEHOLDER]
        src = runs[0] if runs else None
        if e.get("label"):                         # bold label run, then plain text, in one insertion
            ins = self.make_ins(e["label"] + " ", src)
            self._set_bold(ins.find(R), True)
            body = self.make_ins(e["text"], src).find(R)
            self._set_bold(body, False)
            ins.append(body)
        else:
            ins = self.make_ins(e["text"], src)
        new_p.append(ins)
        (anchor.addnext if key == "after" else anchor.addprevious)(new_p)
        self.log(e, f"(new paragraph {key}: ...{self.ptext(anchor)[:120]}...)", self.ptext(new_p))

    # ---- figures
    @staticmethod
    def _png_size(data: bytes):
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise EditError("only PNG images can be swapped in.")
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")

    def op_replace_image(self, e):
        """Swap the image next to a caption ('Figure 4:') for a new PNG of the same shape.
        Image swaps are not tracked changes (Word cannot track them)."""
        cap, _, _ = self.locate(e["caption"], e.get("occurrence"), "caption")
        blip_tag = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
        embed = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
        parent = cap.getparent()
        sibs = list(parent)
        i = sibs.index(cap)
        order = [j for j in (i + 1, i + 2, i - 1, i - 2) if 0 <= j < len(sibs)]
        blips = []
        for j in order:
            blips = [b for b in sibs[j].iter(blip_tag) if b.get(embed)]
            if blips:
                break
        if len(blips) != 1:
            raise EditError(f"expected one image next to {e['caption']!r}, found {len(blips)}.")
        rid = blips[0].get(embed)
        rels = self.pkg.xml("word/_rels/document.xml.rels")
        rel = [r for r in rels if r.get("Id") == rid]
        if not rel:
            raise EditError(f"relationship {rid} not found.")
        target = rel[0].get("Target")
        part = "word/" + target if not target.startswith("/") else target.lstrip("/")
        same_target = [r.get("Id") for r in rels if r.get("Target") == target]
        uses = sum(1 for el in self.doc.iter() for k, v in el.attrib.items()
                   if v in same_target and (k.endswith("}embed") or k.endswith("}id")))
        if uses != 1:
            raise EditError(f"{part} is used {uses} times in the document; not replacing a shared image.")
        new = Path(resolve_repo_path(e["file"])).read_bytes()
        ow, oh = self._png_size(self.pkg.raw(part))
        nw, nh = self._png_size(new)
        if abs(ow / oh - nw / nh) > 0.01 * (ow / oh):
            raise EditError(f"new image is {nw}x{nh}, old is {ow}x{oh}: the shape differs, so Word "
                            "would stretch it. Draw it at the same aspect ratio.")
        self.pkg.set_raw(part, new)
        self.report.append(f"[replace_image{self._tr(e)}] {part} next to '{e['caption']}' replaced by "
                           f"{Path(e['file']).name} ({nw}x{nh}; not a tracked change)")

    def op_set_crop(self, e):
        """Set the crop of the image next to a caption and resize its frame so the image is
        not stretched. 'crop' gives percentages to cut from each side, e.g. {"t": 7.1};
        sides left out are not cut. The width is kept and the height follows the image.
        Not a tracked change (Word cannot track picture formatting)."""
        a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        wp = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
        embed = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
        cap, _, _ = self.locate(e["caption"], e.get("occurrence"), "caption")
        sibs = list(cap.getparent())
        i = sibs.index(cap)
        drawing = None
        for j in (i + 1, i + 2, i - 1, i - 2):
            if 0 <= j < len(sibs):
                ds = [d for d in sibs[j].iter(q("w:drawing")) if any(b.get(embed) for b in d.iter(a + "blip"))]
                if ds:
                    drawing = ds
                    break
        if not drawing or len(drawing) != 1:
            raise EditError(f"expected one image next to {e['caption']!r}.")
        d = drawing[0]
        blip = next(b for b in d.iter(a + "blip") if b.get(embed))
        rid = blip.get(embed)
        rel = [r for r in self.pkg.xml("word/_rels/document.xml.rels") if r.get("Id") == rid][0]
        target = rel.get("Target")
        part = "word/" + target if not target.startswith("/") else target.lstrip("/")
        pw, ph = self._png_size(self.pkg.raw(part))
        crop = {k: float(v) for k, v in e.get("crop", {}).items()}
        src = blip.getparent().find(a + "srcRect")
        if src is None:
            src = etree.Element(a + "srcRect")
            blip.addnext(src)
        before = dict(src.attrib)
        src.attrib.clear()
        for side in ("l", "t", "r", "b"):
            if crop.get(side):
                src.set(side, str(round(crop[side] * 1000)))
        vw = pw * (1 - (crop.get("l", 0) + crop.get("r", 0)) / 100)
        vh = ph * (1 - (crop.get("t", 0) + crop.get("b", 0)) / 100)
        ext = d.find(".//" + wp + "extent")
        cx = int(ext.get("cx"))
        cy_old = int(ext.get("cy"))
        cy = int(round(cx * vh / vw))
        max_cy = int(e.get("max_height_emu", 0)) or None
        if max_cy and cy > max_cy:
            cx, cy = int(round(cx * max_cy / cy)), max_cy
        ext.set("cx", str(cx)); ext.set("cy", str(cy))
        for x in d.iter(a + "ext"):
            if x.get("cx") is not None and x.get("cy") is not None:
                x.set("cx", str(cx)); x.set("cy", str(cy))
        self.report.append(f"[set_crop{self._tr(e)}] {part} next to '{e['caption']}': crop {before} -> "
                           f"{dict(src.attrib)}; frame height {cy_old} -> {cy} EMU, width {cx} "
                           "(not a tracked change)")

    @staticmethod
    def _set_bold(run, bold: bool):
        rpr = run.find(RPR)
        if rpr is None:
            rpr = etree.Element(RPR)
            run.insert(0, rpr)
        for tag in ("w:b", "w:bCs"):
            for el in rpr.findall(tag, NS):
                rpr.remove(el)
        if bold:
            # schema order: rStyle, rFonts, b, bCs, ...
            pos = sum(1 for c in rpr if c.tag in (q("w:rStyle"), q("w:rFonts")))
            rpr.insert(pos, etree.Element(q("w:bCs")))
            rpr.insert(pos, etree.Element(q("w:b")))

    # ---- comments
    def comment_parts(self):
        if not self.pkg.has("word/comments.xml"):
            raise EditError("the document has no comments.")
        c = self.pkg.xml("word/comments.xml")
        ex = self.pkg.xml("word/commentsExtended.xml") if self.pkg.has("word/commentsExtended.xml") else None
        return c, ex

    def thread_index(self):
        c, ex = self.comment_parts()
        info = {}
        for cm in c.findall("w:comment", NS):
            paras = cm.findall(".//w:p", NS)
            last_pid = paras[-1].get(q("w14:paraId")) if paras else None
            text = " ".join("".join(t.text or "" for t in p.iter(T)) for p in paras)
            info[cm.get(WID)] = {"el": cm, "pid": last_pid, "text": text,
                                 "author": cm.get(WAUTHOR)}
        by_pid = {v["pid"]: k for k, v in info.items() if v["pid"]}
        exs = {}
        if ex is not None:
            for e in ex.findall("w15:commentEx", NS):
                exs[e.get(q("w15:paraId"))] = e
        for k, v in info.items():
            e = exs.get(v["pid"])
            v["ex"] = e
            parent_pid = e.get(q("w15:paraIdParent")) if e is not None else None
            v["parent"] = by_pid.get(parent_pid)
        for k, v in info.items():
            root = k
            while info[root]["parent"]:
                root = info[root]["parent"]
            v["root"] = root
        return info

    def find_thread(self, e):
        info = self.thread_index()
        if "thread_id" in e:
            # Word comment id in THIS source file (ids change when Word saves; read them fresh)
            if str(e["thread_id"]) not in info:
                raise EditError(f"comment id {e['thread_id']} not in the source.")
            roots = {info[str(e["thread_id"])]["root"]}
            label = f"comment id {e['thread_id']}"
        elif "thread" in e:
            n = norm(e["thread"]).lower()
            roots = {v["root"] for v in info.values() if n in norm(v["text"]).lower()
                     and (not e.get("thread_author") or v["author"] == e["thread_author"])}
            label = f"thread text {e['thread']!r}"
        elif "tracker" in e:
            # replies by SL name the tracker number: "(#80)", "(#55, #80)", "tracker #80"
            pat = re.compile(r"#%d(?!\d)" % int(e["tracker"]))
            authors = {self.author, "SL", "Sanghwa Lee"}
            roots = {v["root"] for v in info.values() if v["author"] in authors and pat.search(v["text"])}
            label = f"tracker #{e['tracker']}"
        else:
            raise EditError("give 'thread' (text from a comment in the thread) or 'tracker'.")
        if not roots:
            raise EditError(f"no comment thread found for {label}.")
        if len(roots) > 1:
            lines = "\n".join(f"    - {info[r]['author']}: {info[r]['text'][:110]}" for r in sorted(roots, key=int))
            raise EditError(f"{label} matches {len(roots)} threads; use 'thread' with text "
                            f"from the reviewer's comment:\n{lines}")
        root = roots.pop()
        members = [k for k, v in info.items() if v["root"] == root]
        return info, root, members

    def op_reply(self, e):
        info, root, members = self.find_thread(e)
        c, ex = self.comment_parts()
        cid = str(max(int(k) for k in info) + 1)
        pid = new_hex_id(self.para_ids, 0x80000000)
        cm = etree.SubElement(c, q("w:comment"))
        cm.set(WID, cid)
        cm.set(WAUTHOR, self.author)
        cm.set(WDATE, self.date)
        cm.set(q("w:initials"), self.initials)
        paras = [x for x in e["text"].split("\n") if x.strip()]
        for i, para_text in enumerate(paras):
            p = etree.SubElement(cm, P)
            p.set(q("w14:paraId"), pid if i == len(paras) - 1 else new_hex_id(self.para_ids, 0x80000000))
            p.set(q("w14:textId"), "77777777")
            if i == 0:
                r0 = etree.SubElement(p, R)
                rpr0 = etree.SubElement(r0, RPR)
                etree.SubElement(rpr0, q("w:rStyle")).set(q("w:val"), "CommentReference")
                etree.SubElement(r0, q("w:annotationRef"))
            r = etree.SubElement(p, R)
            rpr = etree.SubElement(r, RPR)
            f = etree.SubElement(rpr, q("w:rFonts"))
            for a in ("ascii", "hAnsi", "cs", "eastAsia"):
                f.set(q("w:" + a), "Arial")
            etree.SubElement(rpr, q("w:color")).set(q("w:val"), "000000")
            etree.SubElement(rpr, q("w:sz")).set(q("w:val"), "20")
            etree.SubElement(rpr, q("w:szCs")).set(q("w:val"), "20")
            t = etree.SubElement(r, T)
            t.text = para_text
            t.set(XML_SPACE, "preserve")
        # threading (commentsExtended), durable ids (commentsIds, commentsExtensible)
        done = "1" if e.get("resolve") else (info[root]["ex"].get(q("w15:done"), "0")
                                              if info[root]["ex"] is not None else "0")
        if ex is not None:
            ce = etree.SubElement(ex, q("w15:commentEx"))
            ce.set(q("w15:paraId"), pid)
            ce.set(q("w15:paraIdParent"), info[root]["pid"])
            ce.set(q("w15:done"), done)
        durable = None
        if self.pkg.has("word/commentsIds.xml"):
            ids_root = self.pkg.xml("word/commentsIds.xml")
            taken = {x.upper() for x in ids_root.xpath("//@w16cid:durableId", namespaces=NS)}
            durable = new_hex_id(taken, 0x7FFFFFFF)
            ci = etree.SubElement(ids_root, q("w16cid:commentId"))
            ci.set(q("w16cid:paraId"), pid)
            ci.set(q("w16cid:durableId"), durable)
        if durable and self.pkg.has("word/commentsExtensible.xml"):
            cx = etree.SubElement(self.pkg.xml("word/commentsExtensible.xml"), q("w16cex:commentExtensible"))
            cx.set(q("w16cex:durableId"), durable)
            cx.set(q("w16cex:dateUtc"), self.date)
        # anchor in document.xml next to the thread's existing markers
        for tag in ("w:commentRangeStart", "w:commentRangeEnd"):
            marks = [m for m in self.doc.iter(q(tag)) if m.get(WID) in members]
            if not marks:
                raise EditError(f"thread markers ({tag}) not found in the document body.")
            new = etree.Element(q(tag))
            new.set(WID, cid)
            marks[-1].addnext(new)
        refs = [m for m in self.doc.iter(q("w:commentReference")) if m.get(WID) in members]
        if not refs:
            raise EditError("thread reference mark not found in the document body.")
        ref_run = refs[-1].getparent()
        nr = etree.Element(R)
        etree.SubElement(etree.SubElement(nr, RPR), q("w:rStyle")).set(q("w:val"), "CommentReference")
        etree.SubElement(nr, q("w:commentReference")).set(WID, cid)
        anchor = ref_run.getparent() if ref_run.getparent().tag == DEL else ref_run
        anchor.addnext(nr)
        if e.get("resolve"):
            self._set_done(info, members, "1")
        self.new_comment_ids.append(cid)
        self.report.append(f"[{e.get('op')}{self._tr(e)}] reply in thread started by "
                           f"{info[root]['author']}: \"{info[root]['text'][:90]}\"\n      reply: {e['text']}"
                           + ("\n      thread marked resolved" if e.get("resolve") else ""))

    def op_resolve(self, e):
        info, root, members = self.find_thread(e)
        self._set_done(info, members, "1")
        self.report.append(f"[resolve{self._tr(e)}] thread started by {info[root]['author']}: "
                           f"\"{info[root]['text'][:90]}\" marked resolved")

    @staticmethod
    def _set_done(info, members, val):
        for k in members:
            if info[k]["ex"] is not None:
                info[k]["ex"].set(q("w15:done"), val)

    # ------------------------------------------------------------------ report
    @staticmethod
    def _tr(e):
        return f" #{e['tracker']}" if e.get("tracker") is not None else ""

    def log(self, e, before, after):
        self.report.append(f"[{e['op']}{self._tr(e)}]\n      before: {before[:700]}\n      after:  {after[:700]}")

    def apply(self, edits):
        ops = {"replace": self.op_replace, "delete": lambda e: self.op_replace(e, delete_only=True),
               "insert": self.op_insert, "insert_paragraph": self.op_insert_paragraph,
               "reply": self.op_reply, "resolve": self.op_resolve,
               "replace_image": self.op_replace_image, "set_crop": self.op_set_crop,
               "replace_textbox": self.op_replace_textbox, "replace_cell": self.op_replace_cell,
               "delete_paragraph": self.op_delete_paragraph, "insert_table": self.op_insert_table}
        errors = 0
        for i, e in enumerate(edits, 1):
            op = e.get("op")
            if op not in ops:
                print(f"  edit {i}: unknown op {op!r}", file=sys.stderr)
                errors += 1
                continue
            try:
                ops[op](e)
            except EditError as err:
                print(f"  edit {i} ({op}{self._tr(e)}): {err}", file=sys.stderr)
                errors += 1
        return errors


# =========================================================================== checks

def text_signature(root):
    """Per paragraph: runs of (kind, text) where kind is t (shown) or d (deleted), merged."""
    sig = []
    for p in root.iter(P):
        parts = []
        for el in p.iter(T, DELTEXT):
            if owner_paragraph(el) is not p:
                continue
            kind = "t" if el.tag == T else "d"
            if parts and parts[-1][0] == kind:
                parts[-1][1] += el.text or ""
            else:
                parts.append([kind, el.text or ""])
        sig.append([tuple(x) for x in parts if x[1]])
    return sig


def reject_mine(root, my_ids, my_para_marks):
    root = copy.deepcopy(root)
    for tr in list(root.iter(q("w:tr"))):              # rows inserted by this run (insert_table)
        mark = tr.find("w:trPr/w:ins", NS)
        if mark is not None and mark.get(WID) in my_para_marks:
            tr.getparent().remove(tr)
    for tbl in list(root.iter(q("w:tbl"))):
        if tbl.find("w:tr", NS) is None:
            tbl.getparent().remove(tbl)
    for p in list(root.iter(P)):
        mark = p.find("w:pPr/w:rPr/w:ins", NS)
        if mark is not None and mark.get(WID) in my_para_marks:
            p.getparent().remove(p)
    for el in list(root.iter(INS)):
        if el.get(WID) in my_ids and el.getparent() is not None and el.getparent().tag != RPR:
            el.getparent().remove(el)
    for el in list(root.iter(DEL)):
        if el.get(WID) in my_ids and el.getparent() is not None and el.getparent().tag != RPR:
            for t in el.iter(DELTEXT):
                t.tag = T
            parent, idx = el.getparent(), el.getparent().index(el)
            for child in list(el):
                parent.insert(idx, child)
                idx += 1
            parent.remove(el)
    return root


def run_checks(original_doc_bytes: bytes, new_pkg_bytes: bytes, rv: Reviser) -> list[str]:
    import io
    import zipfile
    problems = []
    orig = etree.fromstring(original_doc_bytes, etree.XMLParser(huge_tree=True))
    z = zipfile.ZipFile(io.BytesIO(new_pkg_bytes))
    new_parts = {}
    for name in z.namelist():
        if name.endswith(".xml") or name.endswith(".rels"):
            try:
                new_parts[name] = etree.fromstring(z.read(name), etree.XMLParser(huge_tree=True))
            except etree.XMLSyntaxError as err:
                problems.append(f"{name} is not well-formed XML: {err}")
    new = new_parts.get("word/document.xml")
    if new is None:
        return problems + ["word/document.xml missing or unreadable"]
    gfx = q("o:gfxdata")
    a = [el.get(gfx) for el in orig.iter() if el.get(gfx) is not None]
    b = [el.get(gfx) for el in new.iter() if el.get(gfx) is not None]
    if a != b:
        problems.append(f"drawing data (o:gfxdata) changed: {len(a)} before, {len(b)} after or values differ")
    if text_signature(reject_mine(new, rv.my_ids, rv.my_para_marks)) != text_signature(orig):
        problems.append("rejecting this run's tracked changes would NOT restore the source text")
    rev_ids = [el.get(WID) for el in new.iter(INS, DEL)]
    if len(rev_ids) != len(set(rev_ids)):
        problems.append("duplicate revision ids")
    for cid in rv.new_comment_ids:
        for tag in ("w:commentRangeStart", "w:commentRangeEnd", "w:commentReference"):
            if not new.xpath(f"//{tag}[@w:id='{cid}']", namespaces=NS):
                problems.append(f"reply {cid}: {tag} missing")
    return problems


# =========================================================================== main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan", help="JSON edit plan")
    ap.add_argument("--source", help="report .docx (overrides the plan)")
    ap.add_argument("--out", help="output .docx (default: next version number); never overwritten")
    ap.add_argument("--from-git", metavar="REV", help="read the source as committed at REV (e.g. HEAD)")
    ap.add_argument("--dry-run", action="store_true", help="apply and check, but do not write a file")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))   # -sig: PowerShell adds a BOM
    src = resolve_repo_path(args.source or plan.get("source") or fail("no source given"))
    out = resolve_repo_path(args.out or plan.get("output") or next_version_path(src))
    if out.exists() and not args.dry_run:
        fail(f"{out.name} already exists; not overwriting. Use --out with a new name.")

    data = read_source(src, args.from_git)
    pkg = Package(data)
    original_doc = pkg.raw("word/document.xml")
    rv = Reviser(pkg, plan.get("author", "SP"), plan.get("initials", "SP"), plan.get("date") or utc_now())

    print(f"Source: {src.name}" + (f" (git {args.from_git})" if args.from_git else ""))
    errors = rv.apply(plan.get("edits", []))
    print("\nChanges:")
    for line in rv.report:
        print("  " + line)
    if errors:
        fail(f"{errors} edit(s) could not be applied (see above). Nothing was written.")

    new_bytes = pkg.to_bytes()
    problems = run_checks(original_doc, new_bytes, rv)
    if problems:
        fail("checks failed, nothing written:\n  - " + "\n  - ".join(problems))
    print(f"\nChecks passed: figures' drawing data unchanged; rejecting these {len(rv.my_ids)} "
          "tracked change(s) restores the source text; replies anchored.")
    if args.dry_run:
        print(f"Dry run: would write {out.name}")
        return
    write_new_file(out, new_bytes)
    print(f"Written: {out}")
    print("Next: open it in Word and check the changes before committing. Then update the tracker "
          "(tools/sync_tracker.py) and the README.")


if __name__ == "__main__":
    main()
