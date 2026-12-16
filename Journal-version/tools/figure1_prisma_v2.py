"""Draw the PRISMA 2020 flow diagram for the JMIR manuscript (numbers from report v19, Figure 1).
v2 (16 Dec 2026): 321 studies and 327 reports; a box for the 1 report added during revision (Zhang et al 2025, #166)."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("figure1_prisma.png")

fig, ax = plt.subplots(figsize=(10, 11))
ax.set_xlim(0, 100)
ax.set_ylim(0, 110)
ax.axis("off")

def box(x, y, w, h, text, fc="white", fs=10.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc=fc, ec="black", lw=1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True, linespacing=1.4)

def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2))

# header
box(10, 102, 88, 6, "Identification of studies via databases and other sources", fc="#FFD966", bold=True, fs=11.5)

# side labels
for y, h, lab in [(80, 20, "Identification"), (26, 52, "Screening"), (2, 22, "Included")]:
    ax.add_patch(FancyBboxPatch((1, y), 6, h, boxstyle="round,pad=0.2", fc="#9DC3E6", ec="#9DC3E6"))
    ax.text(4, y + h / 2, lab, rotation=90, ha="center", va="center", fontsize=11, fontweight="bold")

L, R, W = 10, 58, 40
box(L, 82, W, 16, "Records identified from:\nDatabases (n = 1,315)\nGrey literature (n = 851)\nRegisters (n = 0)")
box(R, 82, W, 16, "Records removed before screening:\nDuplicate records (n = 320)\nRecords marked as ineligible\nby automation tools (n = 293)\nOther reasons (n = 0)", fs=10)
box(L, 66, W, 9, "Records screened\n(n = 1,553)")
box(R, 66, W, 9, "Records excluded\n(n = 1,146)")
box(L, 52, W, 9, "Reports sought for retrieval\n(n = 407)")
box(R, 52, W, 9, "Reports not retrieved\n(n = 18)")
box(L, 30, W, 17, "Reports assessed for eligibility\n(n = 389)")
box(R, 26, W, 25, "Reports excluded (n = 63):\nLanguage (n = 1)\nPopulation (n = 6)\nTopic (n = 40)\nEvidence or record type (n = 11)\nNot relevant to the review\nquestions (n = 2)\nDuplicate (n = 3)", fs=10)
box(R, 6, W, 14, "Reports added during revision\n(n = 1)\nRetrieved by the database\nsearches, not first included", fs=10)
box(L, 6, W, 14, "Studies included in review\n(n = 321)\nReports of included studies\n(n = 327)")

cx = L + W / 2
arrow(cx, 82, cx, 75)
arrow(cx, 66, cx, 61)
arrow(cx, 52, cx, 47)
arrow(cx, 30, cx, 20)
for y in (90, 70.5, 56.5, 38.5):
    arrow(L + W, y, R, y)
arrow(R, 13, L + W, 13)  # report added during revision (Zhang et al 2025, tracker #166)

fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", out)
