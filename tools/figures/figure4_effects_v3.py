"""Figure 4, version 3 (tracker #166, 16 Dec 2026): version 2 plus one Panel A row for
Zhang et al. 2025 (ZHANGMA1), the meta-analysis of generative AI or hybrid chatbots added as an
included record. Values from the v7 extraction (1a.2): depression 0.49, anxiety 0.43, stress
0.10 (plotted as Distress, as in Figure 9), all negative outcomes 0.30 (plotted as Mixed);
post-intervention (37 of 44 effect sizes had no follow-up). Negative affect or mood (0.28) has
no outcome category in this figure and is not plotted.

Version 2 (tracker #16, 15 Dec 2026): same rows and values as figure4_effects.py,
plus an 'Intervention type' column, as the #16 response proposed ("add an intervention-type
column to Figure 4").

Types are from the extraction (base.7 intervention description):
  Panel A  - 'Broader digital': syntheses of apps, web or internet CBT, AI health programmes
             or AI treatment planning, not only chatbots.
           - 'Chatbots, mixed architecture': syntheses pooling rule-based, retrieval-based and
             generative chatbots together. No synthesis pooled generative AI chatbots alone.
  Panel B  - 'Generative AI': Kuta et al. 2026, Cheng and Ng 2026, Zhang 2025.
           - 'Rule-based or hybrid': Tess (Fulmer et al. 2018; Klos et al. 2021), Woebot
             (Fitzpatrick et al. 2017), XiaoE (He et al. 2022; NLP on a RASA dialogue framework).

    python tools/figures/figure4_effects_v2.py OUT.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure4_effects import PANEL_A, PANEL_B, MARKERS, SIZES, COLORS, GRID, TEXT, POST, FU  # noqa: E402

BROADER = {"AI health programs MA", "Internet CBT MA", "MH smartphone apps MA",
           "AI personalized treatment MA", "Youth tech wellbeing MA"}
GENAI_TRIALS = {"Guided LLM session RCT", "AI therapy chatbot RCT", "Caregiver chatbot RCT"}
GENAI_MA = {"Generative AI chatbots MA"}
ZHANG_ROW = ("Generative AI chatbots MA", "Post-intervention", "ZHANGMA1",
             [("Depression", 0.49), ("Anxiety", 0.43), ("Mixed", 0.30), ("Distress", 0.10)], POST)
_i = next(i for i, r in enumerate(PANEL_A) if r[2] == "5DBWEXIN")   # above 'Chatbots in Asia MA' (0.46)
PANEL_A = PANEL_A[:_i] + [ZHANG_ROW] + PANEL_A[_i:]


def row_type(label: str, panel: str) -> str:
    if panel == "A":
        if label in GENAI_MA:
            return "Generative AI or hybrid"
        return "Broader digital" if label in BROADER else "Chatbots, mixed architecture"
    return "Generative AI" if label in GENAI_TRIALS else "Rule-based or hybrid"


def draw(out_path: str) -> None:
    plt.rcParams.update({"font.family": "Arial", "font.size": 8})
    fig = plt.figure(figsize=(1739 / 200, 2046 / 200), dpi=200)   # same size as the image it replaces
    ax = fig.add_axes([0.39, 0.135, 0.43, 0.70])

    rows = [(r, "A") for r in PANEL_A] + [(r, "B") for r in PANEL_B]
    n_a, n = len(PANEL_A), len(rows)
    gap = 0.8
    ys = [n - i + (gap if i < n_a else 0) for i in range(n)]
    for y, ((label, timing, rid, pts, cls), _) in zip(ys, rows):
        for outcome, val in pts:
            ax.scatter(val, y, marker=MARKERS[outcome], s=SIZES[outcome], color=COLORS[cls],
                       linewidths=1.8 if outcome == "Mixed" else 0, zorder=3, clip_on=False)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{r[0]}  ({r[1]})" for r, _ in rows], fontsize=7.6, color=TEXT)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_ylim(min(ys) - 0.7, max(ys) + 0.7)

    ax.set_xlim(0, 0.80)
    ax.set_xticks([0, 0.25, 0.5, 0.75])
    ax.set_xticklabels(["0.00", "0.25", "0.50", "0.75"], fontsize=8.2, color=TEXT)
    ax.tick_params(axis="x", length=0, pad=3)
    for x in (0, 0.25, 0.5, 0.75):
        ax.axvline(x, color=GRID, linestyle=(0, (4, 3)), linewidth=0.8, zorder=1)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("Standardized effect size (favours intervention, per source)", fontsize=10,
                  color="black", labelpad=6)

    # intervention-type column to the right of the plot
    col_x = 1.03
    ax.text(col_x, max(ys) + 1.2, "Intervention type", transform=ax.get_yaxis_transform(),
            fontsize=8.2, fontweight="bold", va="bottom", ha="left")
    for y, ((label, *_), panel) in zip(ys, rows):
        t = row_type(label, panel)
        ax.text(col_x, y, t, transform=ax.get_yaxis_transform(), fontsize=7.6, va="center", ha="left",
                color="black" if t in ("Generative AI", "Generative AI or hybrid") else "#555555",
                fontweight="bold" if t in ("Generative AI", "Generative AI or hybrid") else "normal",
                clip_on=False)

    b_top, b_bot = ys[n_a] + 0.6, ys[-1] - 0.6
    ax.axhspan(b_bot, b_top, color="#F2F2F2", zorder=0)
    a_mid, b_mid = (ys[0] + ys[n_a - 1]) / 2, (ys[n_a] + ys[-1]) / 2
    for mid, text in ((a_mid, "A. Pooled estimates (evidence syntheses)"),
                      (b_mid, "B. Primary trials (between-group)")):
        ax.annotate(text, xy=(0, mid), xycoords=("figure fraction", "data"), xytext=(10, 0),
                    textcoords="offset points", rotation=90, va="center", ha="left",
                    fontsize=9.5, fontweight="bold", color="black")

    x0 = 0.39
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
    colour_handles = [Line2D([], [], linestyle="", marker="o", markersize=8, color=COLORS[FU], label="Follow-up"),
                      Line2D([], [], linestyle="", marker="o", markersize=8, color=COLORS[POST],
                             label="Post-intervention / end of treatment")]
    fig.legend(handles=colour_handles, loc="upper left", bbox_to_anchor=(x0 + 0.08, 0.885), ncol=2,
               frameon=False, fontsize=9, handletextpad=0.3, columnspacing=1.2)

    note = ("Values and timing labels transcribed from extraction cells; direction per each source's own statement.\n"
            "Panel A syntheses share primary studies; Panel B trials also appear inside Panel A pools,\n"
            "so the panels are not independent. Within-group and non-standardized estimates are excluded;\n"
            "Panel B shows only primary trials included in the review. One synthesis pooled only generative\n"
            "AI or hybrid chatbots (Zhang et al. 2025). * Zero plotted where the source states the effect disappeared.\n"
            "MA = meta-analysis, SR = systematic review, RoR = review of reviews, UR = umbrella review.")
    fig.text(x0, 0.075, note, fontsize=6.9, color="#555555", va="top", linespacing=1.35)
    fig.savefig(out_path, dpi=200, facecolor="white")
    print(f"saved {out_path}")


if __name__ == "__main__":
    draw(sys.argv[1])
