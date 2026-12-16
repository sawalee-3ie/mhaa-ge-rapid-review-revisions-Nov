"""Build the JMIR manuscript (.docx) from manuscript_source.txt.

- Citations in the source are written {Surname Year; Surname Year}. They are numbered in order of
  first appearance and rendered JMIR-style as [1], [2,3], [4-6].
- References come from the report's reference lists (v19 text dump), converted to JMIR style,
  plus hand-written entries for the 'other references' and annex references.
- Never overwrites: refuses if the output file exists.

Usage: python build_manuscript.py <source.txt> <v19_dump.md> <out.docx>
"""
import re, sys, unicodedata
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC, DUMP, OUT = map(Path, sys.argv[1:4])
BASE = SRC.parent
if OUT.exists():
    sys.exit(f"ERROR: {OUT} exists; choose another name (never overwrite).")

# ------------------------------------------------------------------ references
dump = DUMP.read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(dump) if l.startswith("## References to studies included"))
other = next(i for i, l in enumerate(dump) if l.startswith("## Other references"))
end = next(i for i, l in enumerate(dump) if l.startswith("# Technical Annexes"))
included_raw = [l for l in dump[start + 1:other] if l.strip()]

def norm(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()

def conv_authors(a):
    a = a.strip().rstrip(".")
    a = re.sub(r",?\s+and\s+", ", ", a)
    etal = a.endswith("et al")
    if etal:
        a = a[:-5].rstrip(", ")
    out = []
    for tok in [t.strip() for t in a.split(",") if t.strip()]:
        words = tok.split()
        if len(words) >= 3 and all(re.fullmatch(r"[A-Z]", w) for w in words[1:]):
            out.append(words[0] + " " + "".join(words[1:]))
        elif len(words) >= 2 and re.fullmatch(r"[A-Z]{1,4}", words[-1]):
            out.append(" ".join(words[:-1]) + " " + words[-1])
        elif len(words) >= 2:  # 'Surname Given Names' -> Surname GN
            out.append(words[0] + " " + "".join(w[0] for w in words[1:] if w[0].isalpha()).upper())
        else:
            out.append(tok)
    s = ", ".join(out)
    return s + (", et al" if etal else "")

def to_jmir(raw):
    m = re.match(r"^(?P<auth>.+?)\.?\s+(?P<year>(?:19|20)\d\d)[a-c]?\.\s+(?P<rest>.*)$", raw)
    if not m:
        return raw
    auth, year, rest = m.group("auth"), m.group("year"), m.group("rest")
    doi = None
    md = re.search(r"https?://doi\.org/(\S+?)\.?\s*$", rest)
    url = None
    if md:
        doi = md.group(1)
        rest = rest[:md.start()].strip()
    else:
        mu = re.search(r"(https?://\S+?)\.?\s*$", rest)
        if mu:
            url = mu.group(1)
            rest = rest[:mu.start()].strip()
    mt = re.match(r"^[‘'](?P<t>.+?)(?:\.[’']|[’']\.)\s*(?P<src>.*)$", rest)
    if mt:
        title, src = mt.group("t"), mt.group("src")
    else:
        title, src = rest, ""
    title = re.sub(r"\s*\[(References|Review)\]\.?", "", title).strip().rstrip(".")
    src = src.strip().rstrip(".")
    ms = re.match(r"^(?P<j>.+?)\s+(?P<v>\d+)\s*(?:\((?P<i>[^)]*)\))?\s*:\s*(?P<p>.+)$", src)
    if ms:
        iss = ms.group("i")
        if iss and re.search(r"\d{4}-\d{3}[\dX]", iss):
            iss = None
        srcj = f"{ms.group('j')} {year};{ms.group('v')}{'(' + iss + ')' if iss else ''}:{ms.group('p').strip()}"
    else:
        mv = re.match(r"^(?P<j>.+?)\s+(?P<v>\d+)(?:\s*\((?P<i>[^)]*)\))?$", src)
        if mv:
            iss = mv.group("i")
            if iss and re.search(r"\d{4}-\d{3}[\dX]", iss):
                iss = None
            srcj = f"{mv.group('j')} {year};{mv.group('v')}{'(' + iss + ')' if iss else ''}"
        elif src:
            srcj = f"{src} {year}"
        else:
            srcj = year
    # journal names in capitals -> title case
    srcj = re.sub(r"\b([A-Z][A-Z\-]{3,}(?:\s+[A-Z][A-Z\-]{1,})+)\b", lambda m: m.group(1).title(), srcj)
    authors = conv_authors(auth)
    for a, b in (("Hennelly Sarah E", "Hennelly SE"), ("Newbold Joseph W", "Newbold JW"),
                 ("Podina Ioana R", "Podina IR"), ("Bucur A,", "Bucur AM,")):
        authors = authors.replace(a, b)
    s = f"{authors}. {title}. {srcj}."
    if doi:
        s += f" [doi: {doi}]"
    elif url:
        s += f" URL: {url}"
    return s

def first_surname(raw):
    return norm(re.split(r"[\s,]", raw.strip(), maxsplit=1)[0])

def year_key(raw):
    m = re.search(r"\s((?:19|20)\d\d[a-c]?)\.\s", raw)
    return m.group(1) if m else None

ENTRIES = [(first_surname(r), year_key(r), r) for r in included_raw]

# hand-written JMIR entries for references not in the included-studies list
MANUAL = {
    "lancet global health 2020": "The Lancet Global Health. Mental health matters. Lancet Glob Health 2020;8(11):e1352. [doi: 10.1016/S2214-109X(20)30432-0]",
    "demyttenaere 2004": "Demyttenaere K, Bruffaerts R, Posada-Villa J, et al; WHO World Mental Health Survey Consortium. Prevalence, severity, and unmet need for treatment of mental disorders in the World Health Organization World Mental Health Surveys. JAMA 2004;291(21):2581-2590. [doi: 10.1001/jama.291.21.2581]",
    "casu 2024": "Casu M, Triscari S, Battiato S, Guarnera L, Caponnetto P. AI chatbots for mental health: a scoping review of effectiveness, feasibility, and applications. Appl Sci 2024;14(13):5889. [doi: 10.3390/app14135889]",
    "coghlan 2023": "Coghlan S, Leins K, Sheldrick S, Cheong M, Gooding P, D'Alfonso S. To chat or bot to chat: ethical issues with using chatbots in mental health. Digit Health 2023;9:20552076231183542. [doi: 10.1177/20552076231183542]",
    "cohen 1988": "Cohen J. Statistical Power Analysis for the Behavioral Sciences. 2nd ed. Hillsdale, NJ: Lawrence Erlbaum Associates; 1988.",
    "docrat 2019": "Docrat S, Besada D, Cleary S, Daviaud E, Lund C. Mental health system costs, resources and constraints in South Africa: a national survey. Health Policy Plan 2019;34(9):706-719. [doi: 10.1093/heapol/czz085]",
    "fitzsimmons-craft 2024": "Fitzsimmons-Craft EE, Rackoff GN, Shah J, et al. Effects of chatbot components to facilitate mental health services use in individuals with eating disorders following online screening: an optimization randomized controlled trial. Int J Eat Disord 2024;57(11):2204-2216. [doi: 10.1002/eat.24260]",
    "hatoum 2025": "Hatoum AH, Coutts-Bain D, Hunnisett N, et al. Digital single-session interventions for depression and self-injurious thoughts and behaviours in young people: a systematic review and meta-analysis. eClinicalMedicine 2025;90:103601. [doi: 10.1016/j.eclinm.2025.103601]",
    "heston 2023": "Heston TF. Safety of large language models in addressing depression. Cureus 2023;15(12):e50729. [doi: 10.7759/cureus.50729]",
    "hipgrave 2025": "Hipgrave L, Goldie J, Dennis S, Coleman A. Balancing risks and benefits: clinicians' perspectives on the use of generative AI chatbots in mental healthcare. Front Digit Health 2025;7:1606291. [doi: 10.3389/fdgth.2025.1606291]",
    "hua 2025": "Hua Y, Siddals S, Ma Z, et al. Charting the evolution of artificial intelligence mental health chatbots from rule-based systems to large language models: a systematic review. World Psychiatry 2025;24(3):383-394. [doi: 10.1002/wps.21352]",
    "linardon 2026": "Linardon J, Bolger T, Anderson C, et al. Digital self-guided single-session interventions for mental health problems: a meta-analysis of randomized controlled trials. Psychol Med 2026;56:e370. [doi: 10.1017/S0033291726106618]",
    "mkhize 2024": "Mkhize M, van der Westhuizen C, Sorsdahl K. Prevalence and factors associated with depression and anxiety among young school-going adolescents in the Western Cape Province of South Africa. Compr Psychiatry 2024;131:152469. [doi: 10.1016/j.comppsych.2024.152469]",
    "moore 2026": "Moore J, Anthis JR, Agnew W, et al. Open problems in chatbots and mental health. arXiv. Preprint posted online 2026. URL: https://arxiv.org/abs/2611.10997",
    "moyo 2025": "Moyo A, Sigwadhi LN, Carries S, et al. The prevalence and correlates of common mental disorders among adolescents and young adults in rural South Africa: analysis of household survey data informed by lived experience experts. BMC Public Health 2025;25:2900. [doi: 10.1186/s12889-025-23890-y]",
    "nyakhar 2025": "Nyakhar S, Wang H. Effectiveness of artificial intelligence chatbots on mental health & well-being in college students: a rapid systematic review. Front Psychiatry 2025;16:1621768. [doi: 10.3389/fpsyt.2025.1621768]",
    "head 2025": "Head KR. Minds in crisis: how the AI revolution is impacting mental health. J Ment Health Clin Psychol 2025;9(3):34-44. [doi: 10.29245/2578-2959/2025/3.1352]",
    "rollwage 2024": "Rollwage M, Habicht J, Juchems K, Carrington B, Hauser TU, Harper R. Conversational AI facilitates mental health assessments and is associated with improved recovery rates. BMJ Innov 2024;10(1-2):4-12. [doi: 10.1136/bmjinnov-2023-001110]",
    "schleider 2025": "Schleider JL, Zapata JP, Rapoport A, et al. Single-session interventions for mental health problems and service engagement: umbrella review of systematic reviews and meta-analyses. Annu Rev Clin Psychol 2025;21:279-303. [doi: 10.1146/annurev-clinpsy-081423-025033]",
    "schleider 2017": "Schleider JL, Weisz JR. Little treatments, promising effects? Meta-analysis of single-session interventions for youth psychiatric problems. J Am Acad Child Adolesc Psychiatry 2017;56(2):107-115. [doi: 10.1016/j.jaac.2016.11.007]",
    "sempe 2026": "Sempé L, Pande S, Lee S, Thota A, Jose AM, Pandey D, Martinez S. A rapid evidence mapping protocol for the Girl Effect Mental Health Anywhere Anytime in South Africa. London: International Initiative for Impact Evaluation (3ie); 2026.",
    "sharp 2023": "Sharp G, Torous J, West ML. Ethical challenges in AI approaches to eating disorders. J Med Internet Res 2023;25:e50696. [doi: 10.2196/50696]",
    "sharp 2026": "Sharp G, Marini S, Tam E, Hu H. Body image and eating disorder education chatbot, JEM, in Australia and Canada: first 6-month real-world survey evaluation. JMIR Hum Factors 2026;13:e90783. [doi: 10.2196/90783]",
    "statistics south africa 2023": "Statistics South Africa. Gender Series Volume X: Gender Disparities in Access to and Use of ICT in South Africa, 2016-2022. Report No. 03-10-27. Pretoria: Statistics South Africa; 2023. URL: https://www.statssa.gov.za/publications/Report-03-10-27/Report-03-10-272022.pdf",
    "straw 2020": "Straw I, Callison-Burch C. Artificial intelligence in mental health and the biases of language based models. PLoS One 2020;15(12):e0240376. [doi: 10.1371/journal.pone.0240376]",
    "thomas 2023": "Thomas J, Graziosi S, Brunton J, et al. EPPI-Reviewer: advanced software for systematic reviews, maps and evidence synthesis. London: EPPI Centre, UCL Social Research Institute, University College London; 2023. URL: https://eppi.ioe.ac.uk/cms/About/AboutEPPIReviewer/tabid/2967/Default.aspx",
    "van der schyff 2023": "van der Schyff EL, Ridout B, Amon KL, Forsyth R, Campbell AJ. Providing self-led mental health support through an artificial intelligence-powered chat bot (Leora) to meet the demand of mental health care. J Med Internet Res 2023;25:e46448. [doi: 10.2196/46448]",
    "vuraloglu 2026": "Vuraloğlu E, Malas HS, Malas EM. Exploring ChatGPT as a digital social support tool for bulimia nervosa. PLoS One 2026;21(3):e0345010. [doi: 10.1371/journal.pone.0345010]",
    "world health organization 1986": "World Health Organization. Young People's Health - a Challenge for Society: Report of a WHO Study Group on Young People and 'Health for All by the Year 2000'. WHO Technical Report Series 731. Geneva: World Health Organization; 1986.",
    "tricco 2018": "Tricco AC, Lillie E, Zarin W, et al. PRISMA extension for scoping reviews (PRISMA-ScR): checklist and explanation. Ann Intern Med 2018;169(7):467-473. [doi: 10.7326/M18-0850]",
    "rethlefsen 2021": "Rethlefsen ML, Kirtley S, Waffenschmidt S, et al. PRISMA-S: an extension to the PRISMA statement for reporting literature searches in systematic reviews. Syst Rev 2021;10(1):39. [doi: 10.1186/s13643-020-01542-z]",
    "abd-alrazaq 2019": "Abd-Alrazaq AA, Alajlani M, Alalwan AA, Bewick BM, Gardner P, Househ M. An overview of the features of chatbots in mental health: a scoping review. Int J Med Inform 2019;132:103978. [doi: 10.1016/j.ijmedinf.2019.103978]",
    "abd-alrazaq 2021": "Abd-Alrazaq AA, Alajlani M, Ali N, Denecke K, Bewick BM, Househ M. Perceptions and opinions of patients about mental health chatbots: scoping review. J Med Internet Res 2021;23(1):e17828. [doi: 10.2196/17828]",
    "humphreys 2025": "Medicines and Healthcare products Regulatory Agency. Digital mental health technology: user and public perspectives on identifying and reporting harms. GOV.UK. 2025. URL: https://www.gov.uk/government/publications/digital-mental-health-technology-user-and-public-perspectives-on-identifying-and-reporting-harms",
    "bui 2024": "[REFERENCE MISSING FROM THE REPORT'S LIST: Bui et al 2024 (Elomia trial, Table 3); the list has only the ClinicalTrials.gov record (University of Pennsylvania 2024). Add full details.]",
    "heinz 2025": "Heinz MV, Mackin DM, Trudeau BM, et al. Randomized trial of a generative AI chatbot for mental health treatment. NEJM AI 2025;2(4). [doi: 10.1056/AIoa2400802]",
    "ali 2025": "Ali M, Ali S, Abbas Q, Abbas Z, Lee SW. Artificial intelligence for mental health: a narrative review of applications, challenges, and future directions in digital health. Digit Health 2025;11:1-25. [doi: 10.1177/20552076251395548]",
}
# keys whose first author in the list differs from the citation surname
ALIAS_PREFIX = {
    "dabou 2025": "Abdelaziz Rashad Dabou",
    "da silva santos 2026": "da Silva Santos",
    "rahsepar meadi 2025": "Rahsepar Meadi",
    "liu and liu 2026": "Liu",
}

def lookup(key):
    key = key.strip()
    snippet = None
    if "~" in key:  # {Surname Year~title words} picks one of several same-author-year entries
        key, snippet = [s.strip() for s in key.split("~", 1)]
    k = norm(key)
    if snippet:
        m = re.match(r"^(.*?)\s+((?:19|20)\d\d[a-c]?)$", k)
        hits = [e for e in ENTRIES if e[0] == m.group(1) and e[1] == m.group(2) and norm(snippet) in norm(e[2])]
        if len(hits) != 1:
            raise KeyError(f"{key}|{snippet}: {len(hits)} matches")
        return to_jmir(hits[0][2]), k + "|" + norm(snippet)
    if k in MANUAL:
        return MANUAL[k], k
    m = re.match(r"^(.*?)\s+((?:19|20)\d\d[a-c]?)$", k)
    if not m:
        raise KeyError(f"bad citation key: {key}")
    sur, yr = m.groups()
    if k in ALIAS_PREFIX:
        pref = norm(ALIAS_PREFIX[k])
        hits = [e for e in ENTRIES if norm(e[2]).startswith(pref) and e[1] == yr]
        if k == "liu and liu 2026":
            hits = [e for e in hits if re.match(r"^Liu\s+\w+,?\s+(and\s+)?Liu", e[2])]
    else:
        hits = [e for e in ENTRIES if e[0] == sur and e[1] == yr]
    if len(hits) != 1:
        raise KeyError(f"{key}: {len(hits)} matches: " + " || ".join(h[2][:90] for h in hits))
    return to_jmir(hits[0][2]), k

ORDER, NUM, REFTEXT, ERRORS = [], {}, {}, []

def cite(keys):
    nums = []
    for key in keys.split(";"):
        key = key.strip()
        try:
            text, k = lookup(key)
        except KeyError as e:
            ERRORS.append(str(e))
            text, k = f"[UNRESOLVED: {key}]", norm(key)
        if k not in NUM:
            ORDER.append(k)
            NUM[k] = len(ORDER)
            REFTEXT[k] = text
        nums.append(NUM[k])
    nums = sorted(set(nums))
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        parts.append(f"{nums[i]}-{nums[j]}" if j - i >= 2 else ",".join(str(n) for n in nums[i:j + 1]))
        i = j + 1
    return "[" + ",".join(parts) + "]"

def resolve(text):
    return re.sub(r"\{([^{}]+)\}", lambda m: cite(m.group(1)), text)

# ------------------------------------------------------------------ docx helpers
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Inches(1))
FONT = "Times New Roman"
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(6)
for lvl, size, ital in ((1, 14, False), (2, 12, False), (3, 12, True)):
    hs = doc.styles[f"Heading {lvl}"]
    hs.font.name, hs.font.size, hs.font.bold, hs.font.italic = FONT, Pt(size), True, ital
    hs.font.color.rgb = RGBColor(0, 0, 0)
    hs.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = hs.element.rPr.rFonts
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    hs.paragraph_format.space_before = Pt(12)
    hs.paragraph_format.space_after = Pt(6)
    hs.paragraph_format.keep_with_next = True

# page numbers in footer
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)

TOKEN = re.compile(r"(\*\*.+?\*\*|\^[^^]+\^)")

def add_runs(p, text, size=None, bold=False, italic=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = p.add_run(part[2:-2]); run.bold = True
        elif part.startswith("^") and part.endswith("^") and len(part) > 2:
            run = p.add_run(part[1:-1]); run.font.superscript = True; run.bold = bold
        else:
            run = p.add_run(part); run.bold = bold
        run.italic = italic or None
        if size:
            run.font.size = Pt(size)

def para(text, style=None, align=None, size=None, bold=False, italic=False, space_after=None):
    p = doc.add_paragraph(style=style)
    add_runs(p, resolve(text), size=size, bold=bold, italic=italic)
    if align:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill)
    tcPr.append(s)

def add_table(caption, rows, note=None):
    para(caption, bold=True, space_after=3).paragraph_format.keep_with_next = True
    cols = len(rows[0])
    t = doc.add_table(rows=0, cols=cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci in range(cols):
            txt = row[ci] if ci < len(row) else ""
            c = cells[ci]
            c.paragraphs[0].paragraph_format.line_spacing = 1.0
            c.paragraphs[0].paragraph_format.space_after = Pt(2)
            add_runs(c.paragraphs[0], resolve(txt), size=9, bold=(ri == 0))
            if ri == 0:
                shade(c, "D9D9D9")
    if ri := len(rows):
        trPr = t.rows[0]._tr.get_or_add_trPr()
        h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trPr.append(h)
    if note:
        p = para(note, size=9, space_after=10)
        p.paragraph_format.line_spacing = 1.0
    else:
        doc.add_paragraph()

def add_figure(path, caption, note):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(BASE / path), width=Inches(6.3))
    p.paragraph_format.keep_with_next = True
    cp = para(caption, bold=True, space_after=2)
    if note:
        np_ = para(note, size=10)
        np_.paragraph_format.line_spacing = 1.0

# ------------------------------------------------------------------ parse source
lines = SRC.read_text(encoding="utf-8").splitlines()
i = 0
in_back = False
words_body = 0
counting = False
abstract_words = 0
in_abstract = False
while i < len(lines):
    line = lines[i].rstrip()
    i += 1
    if not line.strip():
        continue
    if line.startswith("@TITLE "):
        para(line[7:], align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=True)
    elif line.startswith("@AUTHORS "):
        para(line[9:], align=WD_ALIGN_PARAGRAPH.CENTER)
    elif line.startswith("@AFFIL "):
        para(line[7:], align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=0)
    elif line.startswith("@CORR "):
        doc.add_paragraph()
        para(line[6:], size=11)
    elif line.startswith("@ARTTYPE "):
        para(line[9:], size=11)
        doc.add_page_break()
    elif line.startswith("@KEYWORDS "):
        para("**Keywords:** " + line[len("@KEYWORDS Keywords: "):])
        doc.add_page_break()
        in_abstract = False
    elif line.startswith("@TABLE "):
        cap = line[7:]
        rows = []
        while not lines[i].startswith("@END"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        i += 1
        note = None
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i < len(lines) and lines[i].startswith("@NOTE "):
            note = lines[i][6:]
            i += 1
        add_table(cap, rows, note)
        if counting:
            pass
    elif line.startswith("@FIGURE "):
        path, cap, note = [s.strip() for s in line[8:].split("|", 2)]
        add_figure(path, cap, note)
    elif line.startswith("@ABBR "):
        para(line[6:], space_after=0)
    elif line.startswith("@MMA "):
        para(line[5:], space_after=2)
    elif line.startswith("# "):
        h = line[2:]
        if h == "Back Matter":
            counting = False
            continue
        if h == "Abstract":
            in_abstract = True
        if h == "Introduction":
            counting = True
        doc.add_heading(h, level=1)
    elif line.startswith("### "):
        doc.add_heading(line[4:], level=3)
    elif line.startswith("## "):
        doc.add_heading(line[3:], level=2)
    elif line.startswith("- "):
        para(line[2:], style="List Bullet")
        if counting:
            words_body += len(line.split())
    else:
        para(line)
        n = len(re.sub(r"\{[^}]+\}", "", line).split())
        if in_abstract:
            abstract_words += n
        if counting:
            words_body += n

# references
doc.add_heading("References", level=1)
for k in ORDER:
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.line_spacing = 1.0
    add_runs(p, REFTEXT[k], size=11)

doc.save(OUT)
print(f"saved {OUT}")
print(f"references: {len(ORDER)}; abstract words (incl. labels): {abstract_words}; main text words (approx., excl. tables): {words_body}")
if ERRORS:
    print("UNRESOLVED CITATIONS:")
    for e in dict.fromkeys(ERRORS):
        print("  ", e)
