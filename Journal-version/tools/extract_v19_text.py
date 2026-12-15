"""Dump v19 body text (tracked changes accepted) as markdown-ish text, with tables, footnotes and image refs."""
import sys, zipfile, re
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
def q(t): return "{%s}%s" % (W, t)

src, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
doc = etree.fromstring(z.read("word/document.xml"))
rels = etree.fromstring(z.read("word/_rels/document.xml.rels"))
rid2t = {r.get("Id"): r.get("Target") for r in rels}

def deleted(el, stop):
    c = el.getparent()
    while c is not None and c is not stop:
        if c.tag in (q("del"), q("moveFrom")):
            return True
        c = c.getparent()
    return False

def ptext(p, fn_marks=True):
    parts = []
    for el in p.iter():
        if el.tag == q("t") and not deleted(el, p):
            # skip text inside nested textbox paragraphs
            parts.append(el.text or "")
        elif el.tag == q("tab") and not deleted(el, p):
            parts.append("\t")
        elif el.tag == q("footnoteReference") and fn_marks and not deleted(el, p):
            parts.append("[^%s]" % el.get(q("id")))
        elif el.tag == "{%s}blip" % A:
            parts.append(" [IMAGE:%s] " % rid2t.get(el.get("{%s}embed" % R), "?"))
    return "".join(parts)

def pstyle(p):
    e = p.find("w:pPr/w:pStyle", {"w": W})
    return e.get(q("val")) if e is not None else ""

def para_deleted(p):
    # paragraph whose all runs are deleted and mark deleted
    m = p.find("w:pPr/w:rPr/w:del", {"w": W})
    return m is not None and not ptext(p).strip()

lines = []
body = doc.find(q("body"))
for el in body:
    if el.tag == q("p"):
        if para_deleted(el):
            continue
        t = ptext(el).strip()
        st = pstyle(el)
        if not t:
            continue
        if st.lower().startswith("heading"):
            lvl = re.sub(r"\D", "", st) or "1"
            lines.append("\n" + "#" * int(lvl) + " " + t)
        elif el.find("w:pPr/w:numPr", {"w": W}) is not None or "List" in st:
            lines.append("- " + t)
        else:
            lines.append(("[%s] " % st if st else "") + t)
    elif el.tag == q("tbl"):
        lines.append("\n<TABLE>")
        for tr in el.iter(q("tr")):
            if tr.find("w:trPr/w:del", {"w": W}) is not None:
                continue
            cells = []
            for tc in tr.findall(q("tc")):
                cells.append(" / ".join(ptext(p).strip() for p in tc.iter(q("p")) if ptext(p).strip()))
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("</TABLE>\n")

if "word/footnotes.xml" in z.namelist():
    fn = etree.fromstring(z.read("word/footnotes.xml"))
    lines.append("\n# FOOTNOTES")
    for f in fn.findall(q("footnote")):
        t = " ".join(ptext(p, False).strip() for p in f.iter(q("p")))
        if t.strip():
            lines.append("[^%s] %s" % (f.get(q("id")), t.strip()))

open(out, "w", encoding="utf-8").write("\n".join(lines))
print(len(lines))
