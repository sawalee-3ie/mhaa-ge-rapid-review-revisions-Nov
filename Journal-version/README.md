# Journal version (JMIR review article), built from report v19

| File | What it is |
|---|---|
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
