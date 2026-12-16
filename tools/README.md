# Report-revision scripts

These scripts make the same kinds of edits that were used to produce report versions v3–v19:
tracked changes, replies in reviewer comment threads, and the tracker updates that go
with them. New tracked changes and replies are authored "SP" (v8–v19 used "SL"); set
`"author"` and `"initials"` in a plan to use another name. Read the main [README](../README.md) first: its working rules
and decisions still apply.

Requirements: Python 3 with `lxml` (already installed on this machine). Run the scripts
from the repo folder.

## 1. Edit the report: `docx_revise.py`

1. Copy `plans/example_plan.json` to a new plan file (e.g. `plans/v20_plan.json`) and list
   the edits. Use the tracker number on each edit and in every reply ("... (#80)").
2. Dry run: `python tools/docx_revise.py tools/plans/v20_plan.json --dry-run`
   This prints each paragraph before and after, then runs the checks. Nothing is saved.
3. Run it without `--dry-run`. It saves the **next version** (v19 → v20) next to the source.
   The source is never changed, and an existing file is never overwritten.
   **Current convention (SL, 29 Nov): the report stays named v19.** After checking the
   new file in Word, copy it over v19 and delete the new file; git keeps the previous v19.
4. Open the new version in Word, check the edits, and make any hand edits there.
5. Record the outcome with `sync_tracker.py`, update the README's file table, then commit.

Edit types: `replace`, `insert` (before/after anchor text), `delete`,
`insert_paragraph` (after/before a paragraph; optional `label` for a bold lead-in,
`ppr_from` to copy another paragraph's formatting, `ilvl` for the bullet level), `reply`
(in a comment thread found by the comment's text or by a tracker number SL already
cited in it), `resolve`, and `replace_image`. `replace_image` swaps the PNG next to a
figure caption. It refuses if that image is used anywhere else in the report, or if the
new image's shape differs, which would make Word stretch it. Image swaps are not
tracked changes.

`replace_textbox` (16 Dec) makes a tracked replacement in every text box that contains
the `box` text, so Figure 1's drawing and fallback copies both change; `find` must occur
once in each box. `replace_cell` (16 Dec) changes one table cell: `row` is the text that
identifies exactly one row, `col` counts from 0, and the cell text must equal `find`.

`delete_paragraph` deletes a whole paragraph, text and paragraph mark, as a tracked
deletion. `insert_table` inserts a tracked table after a paragraph (`after`). It copies the
table properties from the table that holds the `format_from` text, and takes `widths` (in
twentieths of a point), an optional bold `header` row with `header_fill`, and `rows`. Each
row is marked as inserted, so rejecting the change removes the table. `ppr_from_occurrence`
picks the Nth match of `ppr_from` (for example, to skip the table of contents). First used
for #61 (`tools/plans/v19_tracker61_64.json`).

Figure scripts live in `tools/figures/` (e.g. `figure4_effects.py`, which redraws Figure 4
from values checked against the dataset).

Matching rules:
- Matching uses the text Word shows with tracked changes accepted: earlier insertions
  count and deleted text is ignored. Curly and straight quotes match each other.
- `find` together with `context` must point to exactly one place in the document,
  otherwise the script lists every match. You can also add `"occurrence": N`.

Each run is all or nothing. If any edit fails, nothing is written. Before saving, the
script checks three things:
- The Figure 1 drawing data (`o:gfxdata`) is unchanged. A scripted edit broke this in v2.
- Rejecting this run's tracked changes gives back exactly the source text.
- Every new reply is anchored in the document.

It does **not** edit text boxes (the Figure 1 PRISMA boxes), field results (TOC,
cross-references), headers, footers, footnotes or figures. Make those changes in Word.

If the .docx is open in Word or OneDrive is syncing it, the script cannot read it.
Close it in Word, or add `--from-git HEAD` to work from the last committed version.
Only use `--from-git` if nothing has been saved in Word since that commit.

## 2. Update both trackers: `sync_tracker.py`

This updates the tracker CSV and the Responses doc together, so they stay matched. For
each item it sets:
- the status and the internal note ("What was done / why held")
- the "Final response to reviewer" text

It also moves the entry between Part A (pending) and Part B (resolved) in both files,
relabels the old "Response to reviewer:" as "Draft response (superseded):", and
updates the Part heading counts.

```
python tools/sync_tracker.py --item 80 --status Applied --final "Section 4.1 now ..." --notes "Revised (tracked) in v20, 30 Nov: ..." --report-version v20
python tools/sync_tracker.py --plan tools/plans/tracker_updates.json --report-version v20
```

The default is a dry run. To save, add `--in-place` (it refuses if either file has
uncommitted changes, so every update can be undone with git) or
`--out-dir <folder>` (saves new copies instead).

The script stops rather than rewrite a status or final-response paragraph that contains
tracked changes or hyperlinks. Edit that paragraph in Word instead.
