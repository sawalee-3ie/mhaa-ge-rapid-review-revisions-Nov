# Journal version (JMIR review article), built from report v19

| File | What it is |
|---|---|
| `JMIR_rapid_review_manuscript_v2.8.docx` | **Current manuscript (16 Dec 2026).** v2.7 with RQ 1c implementation count 67 (was 68; MXITFJ4G dropped after the v8 recode). |
| `JMIR_rapid_review_manuscript_v2.7.docx` | Previous manuscript (16 Dec 2026). v2.6 plus corrected counts: Table 1 no conflict declared 181 (56.4) and declared interest 75 (23.4); RQ 1b text was the most common mode of interaction (251 records). |
| `JMIR_rapid_review_manuscript_v2.6.docx` | Previous manuscript (16 Dec 2026). Built from `manuscript_source_v2.txt` and `tools/v19_text_dump_16dec.md` (v19 as of 16 Dec). See 'Changes in v2' below. v2.3 added #111, #138 and #150 to v2.2; v2.4 added #147; v2.5 adds the full Ali et al. 2025 reference and drops 'particularly from Africa' from the Introduction (the paper does not mention Africa); v2.6 uses dataset v8 (MXITFJ4G recoded from other sub-Saharan Africa to high-income or global): abstract 241/321 and Table 1 geography 241 (75.1) and 14 (4.4). v1 and v2.2–v2.5 are kept unchanged. |
| `manuscript_source_v2.txt` | Text source for v2.2. `manuscript_source.txt` is the v1 source, kept unchanged. |
| `tools/v19_text_dump_16dec.md` | v19 text (tracked changes accepted) as of 16 Dec. The reference list comes from this file. |
| `tools/figure1_prisma_v2.py`, `figures/*_v2.png` | Figure 1 with 321 studies and 327 reports and a box for the report added during revision; Figures 2, 3 and 5 copied from the regenerated report figures (`tools/figures/*_v19_tracker166.png`). Figures 4 and 6 are unchanged. |
| `JMIR_rapid_review_manuscript_v1.docx` | Manuscript: title page, structured abstract (BOMRC, about 445 words), keywords, IMRD body, back matter and numbered JMIR-style references. |
| `JMIR_Multimedia_Appendices_1-3_v1.docx` | Appendix 1: PRISMA-ScR and PRISMA-S checklists. Appendix 2: search strategies. Appendix 3: extraction fields. |
| Appendix 4 | Use `Report-revision/Supplementary file 1 - Characteristics of included records.xlsx`. |
| `manuscript_source.txt` | The text source. Edit this file, then rebuild. Do not edit the .docx by hand until the text is stable. |
| `figures/` | Figure 1 (PRISMA) is redrawn by `tools/figure1_prisma.py`. Figures 2 to 6 are copied from the v19 report media (report Figures 2, 4, 5, 6 and 9). |
| `tools/` | `build_manuscript.py`, `build_appendices.py`, `extract_v19_text.py`, and `v19_text_dump.md`, the v19 text with tracked changes accepted. |

Rebuild (the scripts never overwrite: give a new file name, for example v2):

```
python Journal-version/tools/build_manuscript.py Journal-version/manuscript_source.txt Journal-version/tools/v19_text_dump.md Journal-version/JMIR_rapid_review_manuscript_v2.docx
```

Citations in the source are written `{Surname Year}` (`{Surname Year~title words}` when one author has several entries in one year). They are numbered in the order they first appear.

The journal-version decisions from the main README apply: the title, abstract and Introduction are neutral; MHAA is named once (Methods, as the commissioning context); there are no MHAA-specific tables (report Tables 1, 4, 5 and 6 are dropped, and Table 3 is generalized as Table 4); Girl Effect is named only in Funding and Acknowledgments. Search the .docx for `[TO` to find the open items.

## Changes in v2 (16 Dec 2026, SP)

v1 was built from v19 as of 15 Dec, 06:13. v2 brings in the report changes made after that, adapted for a general journal readership (no MHAA-specific allowances such as the 35% attrition figure or the 0.30 SD MDE):

- **Zhang et al. 2025 added as an included record (#166):** 321 studies and 327 reports; all counts and percentages in the abstract, Results, Table 2 and Discussion; Zhang in the meta-analyses paragraph (0.30 across 14 trials, only depression significant), the 'small to moderate' list, RQ 1b (social versus task-focused chatbots; human assistance did not change the effect), RQ 1d (anticipated risks; recommended safeguards) and Limitations; the old `[TO CHECK]` note on #166 removed. The other Zhang 2025 (the guided GPT-4 trial) is now cited as `{Zhang 2025~Optimizing Academic Engagement}`. Table 2 study designs now list systematic reviews with meta-analysis (29), as they now outnumber RCTs (28).
- **Moore et al. 2026 (context):** Introduction (general-purpose chatbot use and reported harms); Discussion (trial design can hide safety outcomes; safety tests may not transfer between cultures and languages; a new Future Research paragraph on crisis response, the untested hand-over, and chat-log de-identification).
- **Group 2 (16 Dec), in general form:** Table 4 adds distress tolerance as a candidate skill (labelled as expert advice, not review evidence), the limits of cognitive restructuring in one session, the hand-over to crisis support without ending the conversation (Shankar et al. 2026), and fixed-set re-testing with an incident register; a new paragraph after Table 4 on attrition allowance (median 23%, range 0%-90%), subgroup monitoring, and the most active feasible comparator.
- **Schleider et al. 2025:** pages 279-303 added (manual entry in `tools/build_manuscript.py`).
- **Figure 2 note:** now says 43 unmapped records, as the map shows (v1 and the report note say 44).
- **Abstract:** 451 words including labels.
- **v2.3 (#111, #138, #150, checked against the PDFs):** RQ 1c adds the Xue et al. 2023 audit (36 health chatbots, 19 scripted and 15 AI; 16 responded appropriately; no results by type); Therabot is described as a waitlist-controlled RCT with 8 weeks of follow-up (Product section and Discussion); Woebot's discontinuation is reported without a cause; the Heinz et al. 2025 placeholder in `tools/build_manuscript.py` is replaced with the full reference. 
- **v2.4 (#147):** Comparison With Prior Work names each source's design; Rollwage et al. 2024 is described as an observational study in which recovery rates improved, and 'better access' is removed (the study did not measure access).
- South Africa stays an example setting (SP decided on 16 Dec to keep it as a case setting in the report).
