"""Figure 4 (Section 4.2): effects of comparable digital mental health interventions.

Redrawn for tracker #81 (30 Nov 2026). The original R script is not in the repo; this
reproduces the original figure's rows and values, with two rows removed from Panel B
because they are not between-group effects from primary trials included in the review:
  - "Single advisory session study" (0.74): a within-group change quoted by a narrative
    review (Cheung et al. 2026, GQ58684V).
  - "LLM chatbot RCT (Zhao)" (0.85): no Zhao record exists; 0.845 is the Therabot trial
    (Heinz et al.) quoted by two reviews (QGK7NR4W, LNR5GJCE); Heinz is not an included study.
Every value below was checked against the extraction (fields 1a.1-1a.3) in
Dataset/extraction_final-revised-SL_n=320 (6 are linked from 326)_v6_ESSI-RCT-1b3-cleared.xlsx.
The record_id for each row is given; where the original label did not name the source,
the mapping was made by matching the plotted values.

    python tools/figures/figure4_effects.py OUT.png
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

POST, FU = "post", "fu"
# (label, timing, record_id, [(outcome, value)], timing class, zero_star)
PANEL_A = [
    ("AI health programs MA", "Post-intervention", "9U5BYY5U", [("Depression", 0.68), ("Anxiety", 0.71)], POST),
    ("AI conversational agents MA", "Post-intervention", "EQHS9APW", [("Depression", 0.644), ("Anxiety", 0.65), ("Distress", 0.70)], POST),
    ("AI mental health RoR", "Short-term (<=8-12 wk)", "HWPKAMP3", [("Depression", 0.61)], POST),
    ("MH chatbots SR-MA", "2-12 wk", "TYHSDU6M", [("Depression", 0.55)], POST),
    ("CBT chatbots MA", "Post-intervention", "8I7Q7PR5", [("Depression", 0.55), ("Anxiety", 0.26)], POST),
    ("Chatbot psychotherapy SR", "Post-intervention", "BBFTECQR", [("Depression", 0.54)], POST),
    ("AI health programs MA", "Follow-up (median 3 mo)", "9U5BYY5U", [("Mixed", 0.52)], FU),
    ("Chatbots in Asia MA", "Post-intervention", "5DBWEXIN", [("Depression", 0.46)], POST),
    ("AI intervention attrition SR", "Post-test", "HLTYB6EM", [("Depression", 0.464)], POST),
    ("Internet CBT MA", "End of intervention", "QSY2UEV9", [("Depression", 0.42), ("Anxiety", 0.24)], POST),
    ("Network-AI chatbots SR", "Post-intervention", "F7N3QNRA", [("Depression", 0.39), ("Distress", 0.33)], POST),
    ("Youth AI chatbots MA", "Post-intervention", "A4C7CN6S", [("Distress", 0.35), ("Anxiety", 0.37)], POST),
    ("CBT-NLP agents MA", "Post-test", "JKN2NHGF", [("Depression", 0.36), ("Anxiety", 0.18)], POST),
    ("MH smartphone apps MA", "5-12 wk follow-up", "ASS6IT6V", [("Depression", 0.35)], FU),
    ("Cancer-care agents SR-MA", "Post-intervention", "4YX6ENHY", [("Depression", 0.07), ("Anxiety", 0.19), ("Mixed", 0.35)], POST),
    ("AI personalized treatment MA", "Longest follow-up", "EBZUW4D9", [("Depression", 0.35), ("Anxiety", 0.08)], FU),
    ("Depression-anxiety chatbots MA", "Post-intervention", "9GKQXL2P", [("Depression", 0.31)], POST),
    ("Healthcare agents UR", "Post-intervention", "U57C38N4", [("Depression", 0.29), ("Anxiety", 0.19)], POST),
    ("Conversational agent RCTs MA", "Post-intervention", "VZINW9IA", [("Depression", 0.29), ("Anxiety", 0.29)], POST),
    ("Youth chatbot interventions SR", "Post-intervention", "2HV2GVAT", [("Distress", 0.28)], POST),
    ("Rule-based vs LLM chatbots MA", "Post-intervention", "K5TTZF6S", [("Depression", 0.283)], POST),
    ("MH smartphone apps MA", "Post-test", "ASS6IT6V", [("Depression", 0.28), ("Anxiety", 0.26)], POST),
    ("AI chatbots depression MA", "8 wk of treatment", "66DDVZZC", [("Depression", 0.26), ("Anxiety", 0.19)], POST),
    ("MH smartphone apps MA", "1-4 wk follow-up", "ASS6IT6V", [("Depression", 0.23)], FU),
    ("Youth tech wellbeing MA", "Post-intervention", "WDKTMUZR", [("Wellbeing", 0.18)], POST),
    ("Conversational agent RCTs MA", "Long-term follow-up", "VZINW9IA", [("Depression", 0.16)], FU),
]
PANEL_B = [
    ("Tess chatbot RCT", "2-4 wk", "BZMQC5LC", [("Depression", 0.68)], POST),
    ("Guided LLM session RCT", "Immediate post (single session)", "CQNUWVPX", [("Wellbeing", 0.53)], POST),
    ("XiaoE CBT chatbot RCT", "1 wk post (T1)", "2XH5HFH9", [("Depression", 0.51)], POST),
    ("Tess Argentina pilot RCT", "8 wk", "G8YPKSF6", [("Anxiety", 0.50)], POST),
    ("AI therapy chatbot RCT", "3 wk", "6XA9SS8X", [("Depression", 0.47)], POST),
    ("Woebot RCT", "2-3 wk", "8KH6BSUU", [("Depression", 0.44)], POST),
    ("Caregiver chatbot RCT", "1-mo follow-up", "CKT5QZSZ", [("Depression", 0.37)], FU),
    ("XiaoE CBT chatbot RCT", "1 mo follow-up (T2)", "2XH5HFH9", [("Depression", 0.31)], FU),
    ("Caregiver chatbot RCT", "2-mo (source: disappeared)*", "CKT5QZSZ", [("Depression", 0.0)], FU),
]

MARKERS = {"Anxiety": "^", "Depression": "o", "Distress": "s", "Mixed": "x", "Wellbeing": "D"}
SIZES = {"Anxiety": 60, "Depression": 52, "Distress": 48, "Mixed": 60, "Wellbeing": 30}
COLORS = {POST: "#2C7FB8", FU: "#D95F0E"}
GRID = "#BDBDBD"
TEXT = "#333333"


def draw(out_path: str) -> None:
    plt.rcParams.update({"font.family": "Arial", "font.size": 8})
    # same pixel size as the image it replaces (1739 x 2046) so the Word layout is unchanged
    fig = plt.figure(figsize=(1739 / 200, 2046 / 200), dpi=200)
    ax = fig.add_axes([0.415, 0.135, 0.565, 0.70])

    rows = PANEL_A + PANEL_B
    n_a, n = len(PANEL_A), len(rows)
    gap = 0.8                                    # space between the panels
    ys = [n - i + (gap if i < n_a else 0) for i in range(n)]
    for y, (label, timing, rid, pts, cls) in zip(ys, rows):
        for outcome, val in pts:
            ax.scatter(val, y, marker=MARKERS[outcome], s=SIZES[outcome], color=COLORS[cls],
                       linewidths=1.8 if outcome == "Mixed" else 0, zorder=3, clip_on=False)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{r[0]}  ({r[1]})" for r in rows], fontsize=8.2, color=TEXT)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_ylim(min(ys) - 0.7, max(ys) + 0.7)

    xmax = 0.80
    ax.set_xlim(0, xmax)
    ax.set_xticks([0, 0.25, 0.5, 0.75])
    ax.set_xticklabels(["0.00", "0.25", "0.50", "0.75"], fontsize=8.2, color=TEXT)
    ax.tick_params(axis="x", length=0, pad=3)
    for x in (0.25, 0.5, 0.75):
        ax.axvline(x, color=GRID, linestyle=(0, (4, 3)), linewidth=0.8, zorder=1)
    ax.axvline(0, color=GRID, linestyle=(0, (4, 3)), linewidth=0.8, zorder=1)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("Standardized effect size (favours intervention, per source)", fontsize=10.5,
                  color="black", labelpad=6)

    # Panel B shading and panel titles
    b_top, b_bot = ys[n_a] + 0.6, ys[-1] - 0.6
    ax.axhspan(b_bot, b_top, xmin=0, xmax=1, color="#F2F2F2", zorder=0)
    a_mid = (ys[0] + ys[n_a - 1]) / 2
    b_mid = (ys[n_a] + ys[-1]) / 2
    for mid, text in ((a_mid, "A. Pooled estimates (evidence syntheses)"),
                      (b_mid, "B. Primary trials (between-group)")):
        ax.annotate(text, xy=(0, mid), xycoords=("figure fraction", "data"), xytext=(10, 0),
                    textcoords="offset points", rotation=90, va="center", ha="left",
                    fontsize=9.5, fontweight="bold", color="black")

    # titles and legends, aligned with the plotting area
    x0 = 0.415
    fig.text(x0, 0.975, "Effects of comparable digital mental health interventions",
             fontsize=13, fontweight="bold", va="top")
    fig.text(x0, 0.950, "Effect size per source and outcome, as extracted (stream 1a, fields 1a.1-1a.3)",
             fontsize=9.8, va="top")
    shape_handles = [Line2D([], [], linestyle="", marker=MARKERS[k], color="black",
                            markersize=7 if k != "Wellbeing" else 5,
                            markeredgewidth=1.8 if k == "Mixed" else 0, label=k)
                     for k in ("Anxiety", "Depression", "Distress", "Mixed", "Wellbeing")]
    leg1 = fig.legend(handles=shape_handles, title="Outcome", loc="upper left",
                      bbox_to_anchor=(x0 - 0.01, 0.928), ncol=5, frameon=False, fontsize=9,
                      title_fontsize=10, handletextpad=0.4, columnspacing=1.2)
    leg1._legend_box.align = "left"
    leg1.get_title().set_position((0, 0))
    colour_handles = [Line2D([], [], linestyle="", marker="o", markersize=8, color=COLORS[FU],
                             label="Follow-up"),
                      Line2D([], [], linestyle="", marker="o", markersize=8, color=COLORS[POST],
                             label="Post-intervention / end of treatment")]
    fig.legend(handles=colour_handles, loc="upper left", bbox_to_anchor=(x0 + 0.08, 0.885), ncol=2,
               frameon=False, fontsize=9, handletextpad=0.3, columnspacing=1.2)

    note = ("Values and timing labels transcribed from extraction cells; direction per each source's own statement.\n"
            "Panel A syntheses share primary studies; Panel B trials also appear inside Panel A pools,\n"
            "so the panels are not independent. Within-group and non-standardized estimates are excluded;\n"
            "Panel B shows only primary trials included in the review. * Zero plotted where the source states\n"
            "the effect disappeared. MA = meta-analysis, SR = systematic review, RoR = review of reviews,\n"
            "UR = umbrella review.")
    fig.text(x0, 0.075, note, fontsize=6.9, color="#555555", va="top", linespacing=1.35)

    fig.savefig(out_path, dpi=200, facecolor="white")
    print(f"saved {out_path}: {len(PANEL_A)} Panel A rows, {len(PANEL_B)} Panel B rows")


if __name__ == "__main__":
    draw(sys.argv[1])
