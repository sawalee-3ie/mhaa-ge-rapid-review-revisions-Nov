# MHAA rapid review – revision workspace (Nov 2026)

Read this before editing anything in this repo. It records where the revision of the
report stands (it is being submitted as the final report, not a preliminary one), what has
been decided, and what is still open. Detailed history of each version is in git.

## Current files (`Report-revision/`)

| File | What it is |
|---|---|
| `GE-Rapid_review-Nov 2026 SL_tracked revisions v19.docx` | **Current working version.** Kept as 'v19' because colleagues were told to use v19, so it is edited in place (see Working rules). All changes are tracked (author SL; from 14 Dec, author SP), with replies in the reviewer comment threads. What changed in v19 is listed below. |
| `GE_RR_Responses_to_reviewers Nov-24-2026_pending-first.docx` | **The responses document.** The tracker records 128 of 165 items addressed: 82 Applied, 13 Applied - partly, and 33 No change (37 Held - to check/decide; as of 14 Dec). Part A = items still pending (a check or decision needed), including partly applied items; Part B = fully resolved items (counts in the Part headings). Each entry has a status line from the tracker. The separate '☒ Done' box audit found 85 ticked comment-thread items (audited 30 Nov); this differs from the tracker outcome count, and an item can be ticked but still pending (#10, #36, #68, #140, #146, #150). |
| `RR_tracked_revision_log_Nov-24-2026.csv` | **The tracker.** Status of every item (Applied / Applied – partly / Held / No change), the final response to the reviewer, and internal notes, sorted pending first. Start here to find what is left. |
| `Archive/…v18.5.docx`, `…v18.docx`, `…v17.docx`, `…v16.docx` | Earlier versions (29 and 28 Nov). v18.5 is v19 before the 29 Nov formatting clean-up. |
| `Archive/…v20 (superseded, built on v18.5).docx`, `…v21 (superseded, built on v18.5).docx` | Superseded. SP's first #81 builds (30 Nov), made on v18.5 before SL's 29 Nov–3 Dec edits were pulled. Their content was redone on the current v19 on 14 Dec (see below); do not use. |
| `Archive/…Preliminary_report… v8, v13–v15.docx` | Earlier versions (26–28 Nov). v8 renamed the author from "Claude" to "SL"; v13 introduced the reply format. v3–v7 and v9–v12 were removed from the folder; they are in git history (commits `b6d22ea`, `fbb5265`). |
| `Archive/GE-Rapid_review-Preliminary_report with comments Oct 2026 SP 1.docx` | Original draft with reviewer comments. **Do not edit.** |
| `Archive/GE_RR_Responses_to_reviewers Nov-24-2026.docx` | Earlier responses document in report order, with SL's notes. Superseded. |

`Dataset/` holds the extraction workbook; earlier workbooks, the section analysis scripts (R) and full-text PDFs (gitignored) are in `Dataset/Archive/`.

- `extraction_final-revised-SL_n=320 (6 are linked from 326)_v6_ESSI-RCT-1b3-cleared.xlsx` is the **current dataset**: `focus_18_24` columns in `baseline` (after `base.5 value`, plus a Codebook row), the Sharp et al. 2025a ED ESSI RCT added as `ESSIRCT1` (EPPI 130138323), and 1b.3 (BEST) cleared for ESSIRCT1 and SW62FV8M (#162). The R scripts still read the original filename.
- `ESSI_RCT_extraction_check v3 SL comments (tracker 162).xlsx` is SL's verification of ESSIRCT1. `MHAA_extraction_framework-v1.docx` defines the extraction fields.
- `maps_18_24` (inside `base.5 value`) marks any **overlap** with ages 18–24 (152 records). `focus_18_24` = Yes marks studies **mainly about** ages 18–24 (15 records, checked by SL on 25 Nov). Four university-student records with no ages reported are "Unclear (not counted)".

`Search saved in Teams/` holds the search log, database exports and grey-literature log used to check the methods sections.

## What changed in v19 (29–30 Nov, all tracked, SL)

- **Clean-up:** 202 leftover Google Docs content controls removed (structural, not tracked); 17 runs of extra spaces deleted.
- **Abstract:** structured without labels; Background adds emotional dependence (#3) and SL's commissioning sentence naming Girl Effect and MHAA (#164, see Decisions); Results summarise every stream; Conclusions give starting points for generative AI interventions in South Africa, with 'low-data access in the languages and language mix young people use'.
- **Section 4.1 moved into the Discussion (#77):** old 4.1 deleted, its content merged into 5.1/5.2 and the start of 5.3; old 4.2–4.8 renumbered **4.1–4.7**. Replies already in comment threads keep the old numbers. **Use the new numbering.**
- **Strength of inference (#38):** few-study findings say 'suggest'; 1.4 states the wording convention; team interpretation labelled.
- **Introduction:** promise of generative AI added (Vuraloğlu et al. 2026, #56). Age terms defined in footnote 1 (moved there by SL): 'young people' about 10–24 and 'adolescents' 10–19, citing WHO 1986 (Technical Report Series 731), also cited in 2.1. SL deleted the South Africa bridging sentence at the end of 1.1's first paragraph (it read as out of nowhere); a cited South Africa paragraph now follows that paragraph: treatment gap close to 92% (Docrat et al. 2019, p. 717), common mental disorders among young people (Moyo et al. 2025: 9.0% of 15–24-year-olds in three rural areas, PHQ-2/GAD-2 screen; Mkhize et al. 2024: 33.5% depression and 20.9% anxiety symptoms among 10–14-year-olds in ten Western Cape schools), checked against the PDFs in `Dataset/Archive/` and added to Other references.
- **Post-search references as context only, not in Sections 3–4 (#165, #66):** Hatoum et al. 2025, Linardon et al. 2026 and Moore et al. 2026 (5.1, 5.5, Limitations); Sharp et al. 2026 (JEM) in 5.1, 5.4, 5.5 and Limitations, with the competing-interests line noting Gemma Sharp is its first author. Ball et al. 2026 (JCPP) in `Dataset/Archive/` came from a web search, not a reviewer, and is not cited.
- **Methods:** publication years stated as 2015 onwards (3.2, executive summary). **Screening corrected (30 Nov):** EPPI-Reviewer machine learning was used at title and abstract (see Decisions); 2.3, abstract Methods, 3.1, Figure 1 and Limitations changed; an outdated footnote in 3.1 (1,312 screened / 534 deprioritized) deleted.
- **Language (#156, #21, #42, #49):** recommendations changed to locally adapted language (see Decisions); evaluation records the language of user input descriptively (Tables 1 and 5).
- **Citations and wording:** Nicol et al. 2022 → Humphries et al. 2026 in 5.2 (drafting error from the October draft); Xu → Xue et al. 2023 in Table 4 (#140); Kerns → Kearns; 'Appendix' → 'Annex' (Annex A/B/C, 'Technical Annexes'); seven redundant 'rather than…' clauses and repeated sentences cut.

Where new words were inserted inside an earlier SL insertion, they carry that insertion's date (harmless; rejecting all changes still restores the original).

## What changed in v19 on 14 Dec (tracked, SP)

Made with `tools/docx_revise.py` and `tools/plans/v20_tracker81_on_SL_v19.json` on SL's save of 3 Dec, then copied into v19 (edited in place, per the working rules). See `tools/README.md` for the scripts.

- **#81 (Holly), resolved:** the 4.1 'Effectiveness' finding reports effect estimates by type, as three sub-bullets: 22 meta-analyses (median 0.35 across 21 on mental health outcomes, 0.18 wellbeing to 0.74 depression; Howcroft et al. 2025 pools empathy ratings), 14 comparative primary studies (between-group median 0.49 across 8, range 0.04–0.68) and 13 single-group studies (6 standardized, 0.31–2.19); 11 records that only cite other studies' estimates and 1 usage association are not counted. The single median 0.47 (not reproducible from the dataset) is removed from 4.1 and 5.4; the 4.1 Gaps sentence and the Figure 5 note (it ended mid-sentence) revised; reply in Holly's thread. Record-level classification: `Dataset/RQ1a_effect_estimates_by_type_tracker81.csv` (from the extraction quotes; PDFs not checked).
- **Figure 4 redrawn** in Python (`tools/figures/figure4_effects.py`; the original R script is not in the repo): same rows and values except two removed from Panel B, 'Single advisory session study' 0.74 (a within-group change quoted by Cheung et al. 2026) and 'LLM chatbot RCT (Zhao)' 0.85 (no Zhao record; the Heinz Therabot value quoted by two reviews). Footnote no longer cut off. Image swap not tracked. The 4.1 sentence describing Figure 4 now covers both panels.
- **Pooled range corrected** from g = 0.18–0.68 to **0.26–0.70** for depression and distress in the abstract, executive summary, 4.1 and 5.1 (0.18 was the youth wellbeing estimate; Li et al. 2023 reports 0.70 for distress; the only lower value is a non-significant 0.07 from a cancer-care review).
- **#145:** six 4.1 'Evidence base' counts are 1–5 higher than the dataset (e.g. user experience 234 vs 229); logged in the tracker, not changed.

## Working rules

- The current version stays named **v19** (SL, 29 Nov). Edit it in place only after checking that the file is not open in Word (no `~$` lock file) and that it matches SL's last save; build on SL's save if it has changed. Git keeps every earlier state. Before a large restructure, ask SL whether to save a new versioned copy.
- Make report changes as tracked changes (author "SL"; Suvarna's edits from 14 Dec use author "SP"), and reply in the relevant reviewer comment thread with the tracker number.
- **Reply format:** one or two short sentences saying how the comment was addressed, then the tracker number in brackets, e.g. "Double negative removed. (#136)", in Arial. No internal notes in replies visible to reviewers. Never rewrite a reply or text SL has edited by hand.
- Do not apply a "Held" item until its check is done or SL has signed it off.
- When an item is resolved, write its **final response to the reviewer** (past tense: what changed and why) in two places that must match: the Responses doc ("Final response to reviewer:" under the status line, with the earlier text relabelled "Draft response (superseded):") and the tracker CSV. Internal notes go in "What was done / why held".
- Refer to comments by **tracker number** (1–165). Word's comment IDs change every time the file is saved, so find a comment by its text, not by an ID recorded earlier.
- Commit and push only when SL asks.

## Decisions already made by SL (do not reopen)

Section numbers below use the new numbering (4.1–4.7) unless an entry says otherwise.

- **PICoST:** "C" stays **Context**.
- **Review type:** "rapid evidence review" with a descriptive analysis; never "rapid scoping review".
- **Final report:** verification is finished; do not say verification or extraction is ongoing, and do not call the report preliminary. Limitations says LLM-generated outputs underwent human verification and residual errors may remain.
- **Protocol citation** is Sempe et al. 2026 (not Lucas et al.).
- **Screening (corrected 30 Nov; the 28 Nov 'all screened manually' decision was wrong):** titles and abstracts were double screened until agreement exceeded 85%, then single screened in the order set by EPPI-Reviewer's active-learning classifier. Screening stopped after a run of consecutive irrelevant records; 200 lower-ranked records (50 from each of four ML score bands) were then screened by hand as QA; the remaining 293 were never screened. Figure 1 follows PRISMA 2020: 2,166 − 320 duplicates − 293 automation = 1,553 screened (including the 200 QA records) → 1,146 excluded → 407 sought. The LLM second screener was explored but not used. Full-text screening and extraction used the two-model LLM pipeline with calibration sets, human verification and a 10% random audit of full-text decisions.
- **Protocol deviations reported:** citation tracking not done; LLM second screener at title and abstract not used. Possibly also the stopping rule (open point 1).
- **Search description (#65, #12, #13, #28):** based on `Search saved in Teams/` and protocol v5. Search A = mental health AND conversational AI AND meta-analysis / umbrella review / review-of-reviews terms (no systematic- or scoping-review terms); Search B = the same AND intervention development / design / feasibility / acceptability / usability terms; 2015 onwards; no language limit (English applied at screening). Database records 1,315 (Ovid A 145 + Ovid B 715 + Cochrane 183 + Epistemonikos 123 + 149) plus grey literature 851 (WHO 480, MHRA 301, EMA 44, FDA 26; SAHPRA 7 documents, none relevant), 1–2 July 2026 = 2,166. Keep 'late June and early July 2026' for the search dates. Annex C gives the strings as recorded. Do not claim which combination was run in Epistemonikos, or that the PRESS review, known-studies check or OSF deposit were done. Not reported (SL, 29 Nov): synthesizing reviews despite the protocol saying they would be catalogued; whether the protocol was registered (#11).
- **No top-up search.** No resources for one; do not offer it to reviewers.
- **'Reviews', not 'review-level records' (#12):** use 'reviews' (systematic, scoping and umbrella reviews, meta-analyses, reviews of reviews).
- **Intervention counts in 3.2:** 299 of 320 records concern chatbots: 132 generative AI or LLM, 42 rule-based, 43 hybrid, 82 not reported or varied (Table 1 uses the same categories). Section 4.2 uses the orchestration field 1b.5 (81 GenAI, 73 rule-based, 26 hybrid), so its counts differ.
- **Route of broader digital evidence (#69):** it entered mainly through reviews that covered chatbots alongside other digital tools (inferred from design and intervention fields; the dataset does not record which search found each record).
- **18–24 evidence:** 152 records (47.5%) overlap ages 18–24, but only 15 (4.7%) primary studies focus on them (10 student samples, 8 GenAI, 8 US, 1 SSA, none South African). If the 15 changes, it appears in the abstract, executive summary, 3.2 (text and table), 5.2 and Table 4.
- **Age framing:** the review uses the WHO range (10–24) to capture transferable findings while focusing on MHAA's group (18–24) where possible; not a protocol deviation. Girl Effect may review it later.
- **Language (#156, 30 Nov):** recommendations say 'language adapted to how young people communicate locally'. For MHAA: mixed-code South African English at launch (as in the Girl Effect chatbot users are recruited from), code-switching accepted, responses in English, local-language versions added if the pilot shows a need. Evidence statements (Humphries et al. 2026: isiZulu rated essential; local-language versions used where offered) stay: MHAA decisions made after the review do not change wording that reports what the evidence found.
- **Kuta et al. 2026 (#104, #105, #149):** the ChatGPT arm had no therapeutic prompt but users were asked to use it like a therapy chatbot; the structured arm delivered solution-focused brief therapy; completion of all nine sessions (39% vs 62%) was app-logged in one arm and self-reported weekly in the other. In 4.2 and 5.1.
- **Tessa (#29, #41, #124):** Sharp et al. 2023 (JMIR 25:e50696) report Tessa was described as rule-based but included a proprietary AI algorithm; the sequence of events is not documented, so the report does not say AI was added after deployment. Told once, in 4.4; other sections point to it.
- **#162 (Sharp et al. 2025a ED ESSI RCT):** included as `ESSIRCT1`, not linked to the co-design paper (2025b), so 320 studies and 326 reports. Report counts were adjusted by adding 1 where it applies (do not re-derive report numbers from the dataset or R scripts; some were edited by hand); not mentioned in the text as an addition. Its information-sheet control counts as a minimal control. Not recalculated: the 4.1 medians (effect 0.47, uptake 68%, completion 69%) and the durability split (12/11/6).
- **References:** Schleider and Weisz 2017 and Schleider et al. 2025 are both correct (#72). Papers published after the search (Sharp et al. 2026 JEM, Linardon et al. 2026, Moore et al. 2026, Vuraloğlu et al. 2026) are cited as context, not as included studies. Treatment gap (#2, #51): 76–85% of people with serious mental disorders untreated in less-developed countries, from Demyttenaere et al. 2004 (JAMA 291:2581–2590; confirm DOI 10.1001/jama.291.21.2581 and issue number); Abd-Alrazaq et al. 2019 is kept only for the chatbot point.
- **#84:** no included primary study used a diagnostic outcome, so "symptoms" wording is correct.
- **Not added:** #79 (regulatory-incentive sentence; no supporting record); #85 kept internal.
- **Publication framing (#164; TO BE CONFIRMED by Suvarna):** one evidence base, two framings.
  - **Report (Girl Effect deliverable):** title and running header neutral. Girl Effect and MHAA are named in the abstract Background (SL's commissioning sentence, 29 Nov, following Holly's #1; this replaced the earlier rule of no MHAA before 1.2) and in the commissioning sentence at the start of 1.2, which now repeats it and could be shortened. The executive summary states implications for generative AI interventions in South Africa and points to 5.3/5.4 for MHAA (naming MHAA there would need Girl Effect's agreement). Review question, methods, results and evidence descriptions stay neutral; MHAA is named only where implications are drawn (1.2, 1.4, 'Implications for MHAA', 5.3–5.5, the MHAA tables, the Figure 10 title, the Conclusions).
  - **Disclosure:** "About this report" has the funding statement and a competing-interests line for Gemma Sharp (author of Sharp et al. 2025a, 2025b and 2026; owner of ED ESSI). Still to confirm: the funder-role statement, and whether Gemma was involved in screening or extracting her own studies.
  - **South Africa as a case setting:** do not add South Africa claims without a citation.
  - **Journal version (later):** neutral title, abstract and Introduction; commissioning context in the Methods or funding statement; 'Implications for MHAA' rewritten as general implications for practice; MHAA named at most once, as an illustrative case; 5.3/5.4 positions and the 5.5 responsibilities table moved to supplementary material or dropped; labelled abstract headings if the journal requires them. Check whether 3ie publishing the report first affects the journal's prior-publication policy.
  - **Why:** keeps the deliverable useful to Girl Effect while the publication reads as a general contribution, and discloses the funder where journals expect it.

## Open points to check before finalising

1. **Screening details (#60):** the run length used as the stopping rule; whether any of the 200 QA records were included; whether the protocol planned recall-based stopping (if so, the stopping rule is a deviation to state in 2.3); the EPPI export totals 1,848 (1,150 + 405 + 293) vs 1,846 in the report.
2. **South Africa scene-setting in 1.1:** cited paragraph added 30 Nov (treatment gap; young people's burden). Still possible: a language sentence (Census 2022 home languages: isiZulu 24.4%, isiXhosa 16.3%, English about 8.7%; Statistics South Africa 2025, *Cultural Dynamics in South Africa*, Report 03-01-84), once that report is in `Dataset/` and the figures are checked.
3. **WHO 1986:** confirm on WHO IRIS that Technical Report Series 731 defines young people as 10–24 and adolescents as 10–19.
4. **Table 1 legend:** the traffic-light legend and "Readiness (G/A/R)" column still talk about "locking". Decide whether to keep the colour column, then re-rate the rows (#47, #50).
5. **Eligibility table (#61) not inserted:** its draft exclusion "AI tools used only for diagnosis or prediction" conflicts with included records; other bracketed cells unconfirmed.
6. **Annex B, "Sensitivity of downstream numbers"** still says the MDE and 35% attrition assumption "will be revised when … extractions are complete", which conflicts with the report being final.
7. **References missing from the list:** Ali et al. 2025 (cited in 1.1), Sempe et al. 2026 (the protocol), Heinz et al. 2025. Schleider et al. 2025 has no volume or page range.
8. **Internal inconsistencies** flagged in the responses document, mostly not fixed: total records 319 / 307 / 325; "35% attrition" vs Table 5 "Retain 35"; uptake n = 58 vs 50 and completion n = 86 vs 67 in 4.1; Prochaska 98% accuracy vs 97%/99%; "cognitive reframing" vs "restructuring"; two tables numbered "Table 1"; Wang 2025a/b; Stephens 2020 vs 2022.
9. **Before circulating:** accept or review changes in Word, refresh fields (table of contents still lists Key messages; list of tables), and check the document page by page.

## Held items needing outside input

- **Girl Effect:** home language of the Humphries et al. participants (#108); how MHAA is described (#1, #5, #9, #32); MHAA design and evaluation choices (#45, #96, #152, #157); guardrail guideline owner (#140); the #164 framing (Suvarna).
- **Source checks:** Heinz et al. 2025 (#138), Rollwage et al. 2024 (#147).
- **Dataset or extraction work:** #16, #26, #33, #81, #86, #88, #155, #158, #161.

See the CSV log for the full list and the reason for each.

## Notes for scripted edits

- Rejecting all scripted changes (author "Claude" up to v7, "SL" from v8) restores the original text; the files pass the docx schema validator.
- Re-serialising document.xml with a minidom-based tool once broke Figure 1 by turning line breaks in the 29 `o:gfxdata` drawing attributes into spaces. After any scripted XML edit, check that every `o:gfxdata` value is unchanged.
- Figure 1's text boxes exist twice (drawing and fallback copy); change both.
