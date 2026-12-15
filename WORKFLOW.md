# How the reviewer comments are being worked through

This file describes the process Sanghwa Lee (SL) followed to address the reviewer comments
from 23 November to 3 December 2026, and how Suvarna Pande (SP) is continuing it from
14 December. Read it with the [README](README.md), which records the decisions already
made, the working rules and the open points. When the two disagree, the README is right.

## The files and what each one is for

| File | Use it for |
|---|---|
| `Report-revision/GE_RR_Responses_to_reviewers Nov-24-2026_pending-first.docx` | **Where each comment is worked on.** One entry per comment. Each entry has the text commented on, the reviewer's comment, a draft response, the proposed revision, what to check before sending, and SL's notes. Part A lists pending items in report order; Part B lists resolved ones. |
| `Report-revision/RR_tracked_revision_log_Nov-24-2026.csv` | **The status list.** Tracker number, section, reviewer, priority, status, final response and internal notes. It does not contain the comment text. Use it for an overview of what is left. |
| `Report-revision/GE-Rapid_review-Nov 2026 SL_tracked revisions v19.docx` | **The report.** All changes are tracked changes, and each change gets a reply in the reviewer's comment thread. It stays named v19 and is edited in place (colleagues were told to use v19). |
| `README.md` | Decisions already made (do not reopen them), working rules, open points, and what changed in each round. |
| `Dataset/`, `Search saved in Teams/` | The extraction dataset and the search records, for checking numbers and methods. Full-text PDFs are not in the repo (they are gitignored). |
| `tools/` | Scripts that make the tracked edits, replies and tracker updates (see `tools/README.md`). The edits for each comment are written as a plan file in `tools/plans/`. |

## The loop for one comment

1. **Pick the next item in Part A of the Responses doc.** Part A is in report order. Skip items that are waiting on Girl Effect or on a decision, and note them.
2. **Read the whole entry and check it.** Compare the comment and the draft response with the current text in v19. Check the facts against the dataset, the search logs or the paper. The draft responses were written on 20–24 Nov in the future tense ("We will…"), before any edits, so some are out of date.
3. **Decide.** Approve, change or reject the proposed revision. If it needs a fact or a decision from someone else, leave it Held and add it to the list of questions for that person.
4. **Edit v19.** Make the change as tracked changes (author SP), and reply in the reviewer's thread in one or two sentences ending with the tracker number, e.g. "Double negative removed. (#136)". No internal notes in replies. Write new text, replies and final responses in ASD-STE100 Simplified Technical English style and avoid LLM-style prose (rules in the README, 'Working rules').
5. **Record the outcome in both trackers.** Write the final response to the reviewer in the past tense (what changed and why). It goes in the Responses doc ("Final response to reviewer:" under the status line, with the old draft relabelled "Draft response (superseded):") and in the CSV, and the two must match. The entry moves from Part A to Part B. Internal notes go in "What was done / why held".
6. **Check v19 in Word**, then update the README ("What changed in v19") and commit. Push only when SL agrees.

With Claude, steps 2, 4 and 5 are done by Claude and steps 1, 3 and 6 by SP: Claude reads the
entry, checks the sources and proposes the edit, the reply and the final response; SP decides;
Claude makes the tracked edits and updates both trackers; SP checks the result in Word.

## Sanghwa's chronology (23 November to 3 December 2026)

Her commits show a consistent order: settle the decisions that affect many comments first,
then work through the report from front to back, closing comments that share a source
together, and apply Girl Effect's answers in one batch once they arrive.

| Date | What was done | Tracker items |
|---|---|---|
| 23–24 Nov | Set-up: revision log, Responses doc and handover notes. **Cross-cutting decisions first:** the scope of the search and how broader digital evidence entered; the 18–24 age flag added to the dataset and applied in one pass; then final responses recorded for the 80 items already resolved. | #65, #69; #8, #15, #34, #53, #62, #70, #71, #80, #113, #114, #117; #74, #75 |
| 24 Nov | **Findings, one source at a time.** Comparators and the small-talk chatbot; the Kuta et al. trial; delayed help-seeking and the Heston scenarios; the Tessa account told once in the safety section; risks beyond suicide and self-harm. | #102; #104, #105, #149, #107; #119, #123; #29, #41, #124; #126, #160; #163 added |
| 26 Nov | **The largest dataset item:** the missing ED ESSI trial added to the dataset and every count in the report adjusted. | #162 |
| 27 Nov | **Front matter:** abstract Background and the treatment-gap source; executive summary order; shorter abstract Results; all replies rewritten in the short format. First pass at the publication framing. | #2, #51, #25, #7; #164 |
| 28 Nov | **Methods checked against the search records:** search strategies, screening, the 'reviews' wording, Annex C; neutral wording of the evidence (#164); emotional dependence; 18–24 focus. | #12, #13, #28, #60, #65; #164; #3, #70 |
| 29 Nov | **Structure and wording:** structured abstract and executive summary; post-search references cited as context; strength-of-inference wording; Section 4.1 moved into the Discussion and 4.2–4.8 renumbered 4.1–4.7. | #1, #20, #30; #165, #66; #38, #53, #56; #77 |
| 30 Nov–3 Dec | **Decisions applied in batches:** the language recommendation once settled; citation fixes; screening corrected (EPPI machine learning was used); a cited South Africa paragraph in 1.1; Done boxes and counts updated. | #156, #21, #42, #49; #140, #143; #60; #53, #58 |
| 14–15 Dec (SP) | SL's trackers and README restored after a merge overwrote them; #81 redone on her latest v19 (effect estimates by type, Figure 4 redrawn, pooled range corrected); #11 (protocol not registered). | #81, #145 (note), #11 |

## Order for the remaining comments

1. **Decisions that unblock other items.** #164 (publication framing, waiting on SP) settles #5, #6 and #10.
2. **High-priority items in report order** that need no outside input: #16, #47 and #50 (Table 1), #59, #61, #145, #150, #155.
3. **The rest of Part A in report order**, closing items that share a source together (for example #146 and #147, both about Rollwage et al. 2024; #45, #96, #115 and #116, all about the 35% attrition assumption).
4. **Girl Effect questions in one message**, sent early so their answers come back while the rest is being done, then applied together.
5. **Before circulating:** accept or review the changes in Word, refresh the table of contents and lists, and check the report page by page (README, open point 9).

## What is left (15 December 2026)

49 items are pending: 37 Held and 12 partly applied. 116 are resolved.

| What it is waiting on | Items | Tracker numbers |
|---|---|---|
| A decision by SP or the team | 10 | 164, 5, 6, 10, 32, 47, 50, 59, 61, 93 |
| Girl Effect or the evaluation team | 11 | 9, 45, 48, 96, 108, 115, 116, 134, 140, 152, 157 |
| A check against the full-text paper | 11 | 17, 52, 82, 99, 111, 132, 138, 139, 144, 146, 147 |
| Dataset or figure work | 10 | 16, 26, 33, 86, 88, 129, 145, 155, 158, 161 |
| A small remainder of a partly applied item | 7 | 18, 36, 60, 64, 68, 150, 151 |

The grouping is based on each item's "why held" note and may shift once an item is opened.

## Time estimate

Based on the pace so far: SL's wording fixes took 10–15 minutes each, #11 took about half an
hour, and #81 (dataset analysis and a redrawn figure) took about three hours. The estimate
is SP's time working with Claude, including reading each result in Word.

| Group | Per item | Total |
|---|---|---|
| Decisions (10) | 15–30 min; #164 about 1 h | 3–5 h |
| Partly applied remainders (7) | 20–30 min | 2–3.5 h |
| Paper checks (11) | 30–45 min, once the PDFs are available | 5.5–8 h |
| Dataset or figure work (10) | 1–2 h; Figure 9 (#129) and the totals (#145) longer | 10–20 h |
| Girl Effect items (11) | One message to draft (1–2 h), then 2–4 h to apply the answers | 3–6 h |
| Final checks before circulating | | 2–3 h |
| **Total** | | **about 25–45 hours, roughly 4–7 working days**, plus Girl Effect's turnaround |

### What could slow it down

- **The full-text PDFs are not in the repo.** The 11 paper checks need them (from SL or the Teams folder).
- **Girl Effect's reply time** decides when their 11 items can close.
- **#164 waits on SP.** Until it is decided, #5, #6 and #10 stay open.
- **The original R scripts for some figures are not in the repo,** so a figure that has to change is redrawn from the dataset (as Figure 4 was), which takes longer than a text edit.
