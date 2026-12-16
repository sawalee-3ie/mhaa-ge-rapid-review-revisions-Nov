# Pending items: decisions needed (updated 16 Dec 2026)

This file lists the tracker items that are still open, grouped by who has to act.
Tracker numbers are as in `Report-revision/RR_tracked_revision_log_Nov-24-2026.csv`.
The full reviewer comments and draft responses are in the Responses doc (Part A).

**7 items are open:** 4 Held (#111, #138, #147, #166) and 3 Applied - partly (#60, #150,
#164). To act on an item, reply with the item number and your choice. Each change is made
as before: tracked in v19 (author SP), a reply in the thread, and the final response in
both trackers.

| Group | Items | Who acts |
|---|---|---|
| 1. You decide | #164 | SP |
| 2. Implications for Girl Effect's evaluation and design | Done 16 Dec | (none) |
| 3. Source PDFs needed | #111, #138, #150, #147 | SP or SL (PDF access) |
| 4. SL or EPPI-Reviewer | #60, #166 | SL |

**Closed from this file:** on 15 Dec, #52, #68, #93, #99, #108, #132, #139, #145 (including
the six 4.1 count corrections) and #151; on 16 Dec, the whole of Group 2 (#9, #45, #48,
#96, #115, #116, #134, #140, #144, #152, #157). Details are in the README and the tracker.

---

## 1. You decide

### #164 (framing): three remaining points
Already done: abstract commissioning sentence removed; 1.2 commissioning sentence kept;
neutral title, header and executive summary.

1. **South Africa as a case setting** (abstract Objective, 1.1). Keep "using South Africa as
   a case setting" as SL wrote it, or remove it. Recommended: keep. It explains the South
   Africa focus without naming MHAA.
2. **Funder-role statement** in "About this report". Add only if true: "Girl Effect staff
   commented on drafts. The authors had final responsibility for the design, analysis,
   interpretation and the decision to publish."
3. **Gemma Sharp's involvement** in screening or extracting her own studies (Sharp et al.
   2025a, 2025b). You or SL to confirm. If she was not involved, add "She was not involved
   in screening or extracting her own studies" to the competing-interests line.

### Not tracker items, also for you before the final report
- **Internal team notes in v19:** comments by SL, Sanghwa Lee and Suvarna Pande on pages 1,
  3, 7, 11 and 20 (for example "@Suvarna how are we going to handle this?" and the OSF
  note). Reviewers should not see them. Decide which to delete.
- **Girl Effect description (#7):** the report has no one-line description of Girl Effect.
  If you want one in 1.2, ask Girl Effect for their preferred wording.
- **README open points:** table renumbering, missing references (Ali et al. 2025, Heinz et
  al. 2025, Schleider et al. 2025 details), Annex B wording, WHO 1986 check, accepting
  changes and refreshing fields.

---

## 2. Implications for Girl Effect's evaluation and design (done 16 Dec)

All drafts were approved by SP and applied to v19 as tracked changes, with replies in the
threads and final responses in both trackers (#9, #45, #48, #96, #115, #116, #134, #140,
#144, #152, #157). The plan is `tools/plans/v19_group2_16dec.json`; the README lists what
changed. The review informs Girl Effect's evaluation, so none of these items needed an
answer from Girl Effect.

---

## 3. Items that need a source PDF

Put the PDFs in `Dataset/Archive/` (gitignored). I will check each one and apply the drafts.

| # | Check | PDF |
|---|---|---|
| #111 | Architecture of the chatbots in Xue et al. 2023 (scoping review, EPPI 130138730); confirm the bracketed examples. | Xue 2023 |
| #138, #150 | Heinz et al. 2025 (Therabot RCT): comparator, follow-up length, outcome wording ("disordered eating", not "eating disorders"); add to the reference list. Also confirm that no included record gives a reason for Woebot's discontinuation. | Heinz 2025 (not an included record) |
| #147 | Rollwage et al. 2024: confirm it is an observational service study and that it reports improved access as well as recovery rates. | Rollwage 2024 (not included) |

---

## 4. Items for SL or EPPI-Reviewer

### #60 (Holly): screening details
Confirm from EPPI-Reviewer: the run length used as the stopping rule; whether any of the
200 QA records were included; whether the protocol's 95% recall stopping rule counts as a
deviation (protocol v5, Appendix D, says it was pre-specified, so it is a deviation if it
was not met); the export total 1,848 vs 1,846 in the report.

### #166: Zhang et al. 2025
PDF checked (15 Dec): a systematic review and meta-analysis of generative or hybrid AI
chatbots (search to March 2025; 14-RCT meta-analysis, ES = 0.30, 95% CI 0.004 to 0.59,
P = .047). It meets the 2.1 eligibility criteria, so it was probably missed.

Check its screening decision in EPPI-Reviewer (excluded, unscreened among the 293, or a
duplicate). Then choose:
- **A.** Add it as an included record, as for #162 (extraction, counts, Figure 4, #16
  wording).
- **B.** Cite it as context only in 5.1 and Limitations, as for the post-search papers
  (#165), and soften the #16 sentence.

Either way, the #16 sentence in 4.1 ("the only generative AI-specific pooled estimates
were not significant") must change.

---

## Suggested order

1. Decide the three #164 points and the internal notes.
2. Ask SL for the Group 4 EPPI checks, and add the Group 3 PDFs.
3. Before circulating: the README open points.
