"""Figure 9 (Section 4.5): measurement matrix by outcome domain.

Redrawn for tracker #129 (15 Dec 2026). The original R script is not in the repo. Counts are
transcribed from the figure in v19 (which SL hand-edited for #162: SUS 26, DASS-21 12, n = 193;
README: do not re-derive report numbers from the dataset). Changes from the original:
  - the DASS-21 (depression, anxiety and stress subscales) is shown under Depression and Anxiety as
    well as Distress / stress, as the reviewer suggested;
  - a note says instruments with subscales appear under each domain they measure;
  - the footnote's internal wording ('C14 SA-validation marker layer') is replaced with plain text.

    python tools/figures/figure9_measures.py OUT.png
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# (domain, colour, [(instrument label, records, psychometrics reported)])
DATA = [
    ("Depression", "#66C2A5", [("PHQ-9", 54, True), ("PHQ-8", 15, True), ("BDI", 13, True),
                               ("DASS-21 (depression)", 12, True), ("CES-D", 7, False), ("HAM-D", 5, True),
                               ("PHQ-A", 3, False), ("EPDS", 3, True)]),
    ("Anxiety", "#FC8D62", [("GAD-7", 48, True), ("DASS-21 (anxiety)", 12, True), ("STAI", 9, True), ("SCARED", 1, False)]),
    ("Distress / stress", "#8DA0CB", [("PSS", 20, True), ("DASS-21 (stress)", 12, True), ("K-10/K-6", 5, False)]),
    ("Wellbeing", "#E78AC3", [("WHO-5", 13, True), ("WEMWBS", 8, True), ("SWLS", 7, False)]),
    ("Alliance / trust", "#A6D854", [("WAI", 18, False)]),
    ("Usability / acceptability", "#FFD92F", [("SUS", 26, True), ("CSQ-8", 4, False)]),
    ("Loneliness", "#E5C494", [("UCLA", 8, False)]),
    ("Suicide risk", "#B3B3B3", [("C-SSRS", 1, True)]),
]
TEXT = "#333333"


def draw(out_path: str) -> None:
    plt.rcParams.update({"font.family": "Arial", "font.size": 8})
    W, H, DPI = 1962, 1273, 200            # same pixel size as the image it replaces
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    ax = fig.add_axes([0.275, 0.095, 0.69, 0.79])

    ys, labels, y = [], [], 0.0
    group_spans = []
    for domain, colour, rows in DATA:
        top = y
        for name, n, star in rows:
            ax.barh(-y, n, height=0.68, color=colour, zorder=2)
            ax.text(n + 1.0, -y, f"{n}", va="center", ha="left", fontsize=7.3, color=TEXT)
            if star:
                ax.scatter(n + 3.6 if n >= 10 else n + 3.2, -y, marker=(6, 2, 0), s=46, color=TEXT, linewidths=0.7, zorder=3)
            ys.append(-y); labels.append(name)
            y += 1
        group_spans.append((domain, -top, -(y - 1)))
        y += 0.5
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=7.3, color=TEXT)
    ax.tick_params(axis="y", length=0, pad=3)
    for domain, a, b in group_spans:
        ax.annotate(domain, xy=(0.012, (a + b) / 2), xycoords=("figure fraction", "data"),
                    ha="left", va="center", fontsize=7.4, fontweight="bold")
    ax.set_ylim(-(y - 0.5) - 0.2, 0.8)
    ax.set_xlim(0, 62)
    ax.set_xticks([0, 20, 40, 60])
    ax.tick_params(axis="x", length=0, labelsize=7.3, colors=TEXT)
    for x in range(0, 61, 10):
        ax.axvline(x, color="#E5E5E5", linewidth=0.8, zorder=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("Records", fontsize=8.5, labelpad=4)

    fig.text(0.153, 0.985, "Measurement matrix: what is measured, with what, and with what evidence",
             fontsize=10.5, fontweight="bold", va="top")
    fig.text(0.153, 0.955, "Records naming each instrument, grouped by outcome domain (stream 1e, field 1e.1; n = 193)",
             fontsize=8.6, va="top")
    fig.legend(handles=[Line2D([], [], linestyle="", marker=(6, 2, 0), markersize=8, color=TEXT,
                               label="Psychometric properties\nreported (any setting)")],
               loc="upper left", bbox_to_anchor=(0.51, 0.935), frameon=False, fontsize=7.3, handletextpad=0.6)
    note = ("* = at least one record discusses the instrument's psychometric properties (field 1e.3), in any setting. "
            "No record reports validation in a sub-Saharan African population or a South African language.\n"
            "Instruments with subscales (e.g., the DASS-21) are shown under each domain they measure, so a record may appear "
            "in more than one domain. Keyword-based counts; records, not unique studies.")
    fig.text(0.153, 0.035, note, fontsize=6.0, color="#555555", va="top", linespacing=1.35)
    fig.savefig(out_path, dpi=DPI, facecolor="white")
    print(f"saved {out_path}")


if __name__ == "__main__":
    draw(sys.argv[1])
