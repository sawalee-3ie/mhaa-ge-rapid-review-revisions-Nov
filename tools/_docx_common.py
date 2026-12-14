"""Shared helpers for the report-revision scripts (docx_revise.py, sync_tracker.py).

A .docx is a ZIP of XML parts. These helpers read a package (from disk or from a
git revision), parse the parts that need changing with lxml, and write a NEW
file: parts that were not changed are copied byte for byte.
"""
from __future__ import annotations

import io
import random
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from lxml import etree

REPO_ROOT = Path(__file__).resolve().parent.parent

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "w15": "http://schemas.microsoft.com/office/word/2012/wordml",
    "w16cid": "http://schemas.microsoft.com/office/word/2016/wordml/cid",
    "w16cex": "http://schemas.microsoft.com/office/word/2018/wordml/cex",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "o": "urn:schemas-microsoft-com:office:office",
}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(tag: str) -> str:
    """'w:p' -> '{namespace}p'."""
    prefix, local = tag.split(":")
    return "{%s}%s" % (NS[prefix], local)


PARSER = etree.XMLParser(huge_tree=True, remove_blank_text=False,
                         resolve_entities=False, no_network=True)


def fail(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


# --------------------------------------------------------------------------- source / output

def find_git() -> str | None:
    git = shutil.which("git")
    if git:
        return git
    # GitHub Desktop ships its own git; use the newest one.
    base = Path.home() / "AppData" / "Local" / "GitHubDesktop"
    found = sorted(base.glob("app-*/resources/app/git/cmd/git.exe"))
    return str(found[-1]) if found else None


def resolve_repo_path(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else (REPO_ROOT / p)


def read_source(path: Path, git_rev: str | None = None) -> bytes:
    """Read a file from disk, or the version committed at `git_rev` (e.g. HEAD)."""
    if git_rev:
        git = find_git()
        if not git:
            fail("--from-git needs git, which was not found (PATH or GitHub Desktop).")
        rel = path.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
        res = subprocess.run([git, "-C", str(REPO_ROOT), "show", f"{git_rev}:{rel}"],
                             capture_output=True)
        if res.returncode != 0:
            fail(f"git could not read {rel} at {git_rev}: {res.stderr.decode(errors='replace').strip()}")
        return res.stdout
    try:
        return path.read_bytes()
    except FileNotFoundError:
        fail(f"file not found: {path}")
    except PermissionError:
        fail(f"cannot read {path.name}: it is in use (open in Word, or OneDrive is syncing it). "
             "Close it in Word and try again, or add --from-git HEAD to use the last committed version.")


def write_new_file(path: Path, data: bytes) -> None:
    """Create `path`; never overwrite an existing file."""
    try:
        with open(path, "xb") as fh:
            fh.write(data)
    except FileExistsError:
        fail(f"{path} already exists. These scripts never overwrite a file: choose another --out name.")


def next_version_path(src: Path) -> Path:
    m = re.search(r"v(\d+)(\.docx)$", src.name)
    if m:
        return src.with_name(src.name[: m.start()] + f"v{int(m.group(1)) + 1}" + m.group(2))
    return src.with_name(src.stem + " v2.docx")


# --------------------------------------------------------------------------- package

class Package:
    """A .docx held in memory. Parsed parts are re-serialised on save; all others are copied."""

    def __init__(self, data: bytes):
        try:
            self.zf = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile:
            fail("the source is not a valid .docx (zip) file.")
        self.infos = [i for i in self.zf.infolist() if not i.filename.endswith("/")]
        self.names = {i.filename for i in self.infos}
        self._trees: dict[str, etree._Element] = {}
        self._raw_overrides: dict[str, bytes] = {}

    def set_raw(self, name: str, data: bytes) -> None:
        """Replace a non-XML part (e.g. an image) with new bytes."""
        if name not in self.names:
            fail(f"part {name} not found in the package.")
        self._raw_overrides[name] = data

    def has(self, name: str) -> bool:
        return name in self.names

    def xml(self, name: str) -> etree._Element:
        if name not in self._trees:
            self._trees[name] = etree.fromstring(self.zf.read(name), PARSER)
        return self._trees[name]

    def raw(self, name: str) -> bytes:
        return self.zf.read(name)

    def to_bytes(self) -> bytes:
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for info in self.infos:
                if info.filename in self._trees:
                    data = etree.tostring(self._trees[info.filename].getroottree(),
                                          xml_declaration=True, encoding="UTF-8", standalone=True)
                elif info.filename in self._raw_overrides:
                    data = self._raw_overrides[info.filename]
                else:
                    data = self.zf.read(info.filename)
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, data)
        return out.getvalue()


# --------------------------------------------------------------------------- ids

def all_para_ids(pkg: Package) -> set[str]:
    ids: set[str] = set()
    for name in pkg.names:
        if name.startswith("word/") and name.endswith(".xml"):
            ids.update(re.findall(rb'w14:paraId="([0-9A-Fa-f]{8})"', pkg.raw(name)))
    return {i.decode().upper() for i in ids}


def new_hex_id(taken: set[str], limit: int = 0x7FFFFFFF) -> str:
    """Random 8-digit hex id below `limit` (OOXML caps paraId/durableId), not already in `taken`."""
    while True:
        v = "%08X" % random.randint(0x10000000, limit - 1)
        if v not in taken:
            taken.add(v)
            return v


# --------------------------------------------------------------------------- paragraph text

def owner_paragraph(el):
    cur = el.getparent()
    while cur is not None and cur.tag != q("w:p"):
        cur = cur.getparent()
    return cur


def has_ancestor(el, tags: set[str], stop=None) -> bool:
    cur = el.getparent()
    while cur is not None and cur is not stop:
        if cur.tag in tags:
            return True
        cur = cur.getparent()
    return False


def visible_text(p) -> str:
    """Paragraph text as Word shows it with all tracked changes accepted (deleted text left out)."""
    out = []
    for el in p.iter(q("w:t"), q("w:tab")):
        if owner_paragraph(el) is not p:
            continue
        if has_ancestor(el, {q("w:del"), q("w:moveFrom")}, stop=p):
            continue
        out.append("\t" if el.tag == q("w:tab") else (el.text or ""))
    return "".join(out)


def pstyle(p) -> str:
    el = p.find("w:pPr/w:pStyle", NS)
    return el.get(q("w:val")) if el is not None else ""
