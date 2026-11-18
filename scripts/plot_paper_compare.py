"""P7 figure: our ROUGE next to the paper's Figure 2 (CMVA-GS). Numbers come from the committed comparison reports.

  python scripts/plot_paper_compare.py   # reports/test_sft2_a_vs_paper{,_B4}.json -> reports/p7_rouge_vs_paper.png
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import _bootstrap  # noqa: F401,E402
from cmva.config import load_config, resolve  # noqa: E402

METRICS = [("rouge1", "ROUGE-1"), ("rouge2", "ROUGE-2"), ("rougeL", "ROUGE-L"), ("rougeLsum", "ROUGE-Lsum")]
# reference palette (dataviz skill), light mode; validated: all checks pass, aqua needs visible labels (they are printed)
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e8e7e4"
SERIES = [("CMVA-GS (paper, Fig. 2)", "#2a78d6"), ("Ours: router + profile, 1 call (A3)", "#eb6834"),
          ("Ours: router only, no profile (B4)", "#1baf7a")]


def rows(report: Path, system: str) -> dict:
    sec = json.loads(report.read_text())["sections"]
    table = next(v for k, v in sec.items() if k.startswith("ROUGE, single reference"))
    return next(r for r in table if r["system"] == system)


def column(ax, x, w, h, color):
    ax.add_patch(Rectangle((x, 0), w, h, linewidth=0, facecolor=color))


def main():
    cfg = load_config("eval")
    rep = resolve(cfg["paths"]["reports"])
    a3 = rows(rep / "test_sft2_a_vs_paper.json", "A3_router_profile_g17")
    b4 = rows(rep / "test_sft2_a_vs_paper_B4.json", "B4_router_g17")
    paper = rows(rep / "test_sft2_a_vs_paper.json", "CMVA-GS (paper, Fig. 2)")
    data = [paper, a3, b4]

    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    w, gap = 0.21, 0.014
    for i, (key, _) in enumerate(METRICS):
        for j, ((_name, color), r) in enumerate(zip(SERIES, data)):
            x = i - 1.5 * w + j * w + gap / 2
            h = r[key]
            column(ax, x, w - gap, h, color)
            if r.get(f"{key}_low") is not None:
                ax.plot([x + (w - gap) / 2] * 2, [r[f"{key}_low"], r[f"{key}_high"]], color=INK, linewidth=1, solid_capstyle="butt")
            top = r.get(f"{key}_high") or h
            ax.text(x + (w - gap) / 2, top + 0.004, f"{h:.3f}", ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.set_xlim(-0.55, len(METRICS) - 0.45)
    ax.set_ylim(0, 0.30)
    ax.set_xticks(range(len(METRICS)), [m for _, m in METRICS], fontsize=9, color=INK)
    ax.set_yticks([0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30])
    ax.tick_params(axis="y", labelsize=8, colors=INK2, length=0)
    ax.tick_params(axis="x", length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.axhline(0, color=INK2, linewidth=0.8)
    handles = [Rectangle((0, 0), 1, 1, facecolor=c, linewidth=0) for _, c in SERIES]
    ax.legend(handles, [n for n, _ in SERIES], loc="upper left", ncol=3, frameon=False, fontsize=8, handlelength=1, handleheight=1,
              labelcolor=INK, bbox_to_anchor=(0, 1.13))
    ax.set_title("ROUGE on MIC, single reference: ours vs the paper's best model", loc="left", fontsize=11, color=INK, pad=30)
    fig.text(0.01, 0.01, "Ours: value-conditioned LoRA generator (Ministral-3-8B), 1,500 leak-free test questions, run a; whiskers = 95% CI. "
             "Paper values read off its Figure 2 (no CI reported).", fontsize=6.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out = rep / "p7_rouge_vs_paper.png"
    fig.savefig(out, facecolor=SURFACE)
    print(out)


if __name__ == "__main__":
    main()
