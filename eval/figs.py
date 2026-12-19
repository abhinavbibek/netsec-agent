# figures for the report. run: python -m eval.figs
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

OUT = "report/figs"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e5e5e5"
plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman No9 L"],
                     "mathtext.fontset": "stix", "pdf.fonttype": 42,
                     "axes.edgecolor": MUTED, "axes.linewidth": 0.6, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False})


def confusion():
    s = pd.read_parquet("results/detector/test_scores.parquet")
    cls = json.load(open("models/meta.json"))["classes"]
    m = confusion_matrix(s.y, s.pred, labels=cls, normalize="true")
    n = confusion_matrix(s.y, s.pred, labels=cls).sum(1)
    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    ax.imshow(m, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(cls)):
        for j in range(len(cls)):
            v = m[i, j]
            ax.text(j, i, "0" if v < 0.005 else f"{v:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if v > 0.6 else (INK if v >= 0.005 else MUTED))
    ax.set_xticks(range(len(cls)), cls)
    ax.set_yticks(range(len(cls)), [f"{c}  ({k:,})" for c, k in zip(cls, n)])
    ax.tick_params(length=0)
    ax.set_xlabel("predicted class")
    ax.set_ylabel("true class (test rows)")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-.5, len(cls)), minor=True)
    ax.set_yticks(np.arange(-.5, len(cls)), minor=True)
    ax.grid(which="minor", color="white", lw=1.5)
    ax.tick_params(which="minor", length=0)
    fig.tight_layout(pad=0.3)
    fig.savefig(bbox_inches="tight", pad_inches=0.02, fname=f"{OUT}/confusion.pdf")


def energy():
    # one pair per case, sorted by base energy, line shows the saving
    d = pd.read_csv("results/agent/per_case.csv")
    d = d[d.run.isin(["runs/base", "runs/lean"])]
    g = d.groupby(["case", "run"]).joules.agg(["mean", "min", "max"]).div(1000).unstack("run")
    g = g.sort_values(("mean", "runs/base"))
    x = np.arange(len(g))
    fig, ax = plt.subplots(figsize=(3.45, 1.9))
    ax.vlines(x, g[("mean", "runs/lean")], g[("mean", "runs/base")], color="#cfcfcf", lw=1.2, zorder=1)
    for run, col, name in [("runs/base", BLUE, "base"), ("runs/lean", ORANGE, "lean")]:
        ax.vlines(x, g[("min", run)], g[("max", run)], color=col, lw=0.8, zorder=2)
        ax.plot(x, g[("mean", run)], "o", ms=4, color=col, mec="white", mew=0.6, zorder=3)
        m = d[d.run == run].joules.mean() / 1000
        ax.axhline(m, color=col, lw=0.6, ls=(0, (3, 2)), zorder=0)
        ax.text(len(g) - 0.1, m, f"{name}\nmean {m:.1f}", color=INK, fontsize=6.5, ha="left", va="center")
    ax.set_xticks(x, [c[4:] for c in g.index], fontsize=5.5)
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("case (sorted by base energy)")
    ax.set_ylabel("package energy per run (kJ)")
    ax.set_ylim(0, 11)
    ax.set_xlim(-0.7, len(g) - 0.3)
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3)
    fig.savefig(bbox_inches="tight", pad_inches=0.02, fname=f"{OUT}/energy.pdf")


def tradeoff():
    # energy against decision quality on the same 24 cases
    s = json.load(open("results/agent/summary.json"))
    p = json.load(open("results/agent/policy.json"))["first_policy"]
    rows = [("base", BLUE, s["base"]), ("lean", ORANGE, s["lean"])]
    rows = [(n, c, v["resources_per_investigation"]["joules"]["mean"] / 1000, v["agent"]["accuracy_all"],
             v["agent"]["accuracy_decided"]) for n, c, v in rows]
    rows += [("lean, no KB", MUTED, s["lean-diagnostic"]["resources_per_investigation"]["joules"]["mean"] / 1000,
              s["lean-diagnostic"]["agent"]["accuracy_all"], s["lean-diagnostic"]["agent"]["accuracy_decided"]),
             ("lean + rule", MUTED, p["joules"] / 1000, p["quality"]["accuracy_all"], p["quality"]["accuracy_decided"])]
    fig, ax = plt.subplots(figsize=(3.45, 2.1))
    for y, lab in [(0.75, "detector"), (0.625, "no-LLM rule")]:
        ax.axhline(y, color=MUTED, lw=0.6, ls=(0, (1, 1.5)), zorder=0)
        ax.text(2.05, y + 0.008, lab, color=MUTED, fontsize=6.5, ha="left", va="bottom")
    # lean and lean without KB used the same energy, so they are drawn slightly apart
    dodge = {"lean": 0.08, "lean, no KB": -0.08}
    place = {"base": (0.12, 0.55, "left"), "lean": (0.12, 0.66, "left"), "lean, no KB": (-0.12, 0.40, "right"),
             "lean + rule": (0.12, 0.65, "left")}
    for n, c, e, a, dec in rows:
        e = e + dodge.get(n, 0)
        ax.vlines(e, a, dec, color=c, lw=1.0, zorder=1)
        ax.plot(e, a, "o", ms=4.5, color=c, mec="white", mew=0.6, zorder=3)
        ax.plot(e, dec, "o", ms=4.5, mfc="white", mec=c, mew=1.0, zorder=3)
        dx, y, ha = place[n]
        ax.text(e + dx, y, n, fontsize=6.5, color=INK, va="center", ha=ha)
    ax.plot([], [], "o", ms=4.5, color=INK, mec="white", label="all runs (abstain = wrong)")
    ax.plot([], [], "o", ms=4.5, mfc="white", mec=INK, label="decided runs only")
    ax.legend(frameon=False, fontsize=6.5, loc="lower right", handletextpad=0.3, borderaxespad=0.2)
    ax.set_xlim(2, 9.3)
    ax.set_ylim(0.2, 0.9)
    ax.set_xlabel("package energy per run (kJ)")
    ax.set_ylabel("accuracy")
    ax.grid(color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3)
    fig.savefig(bbox_inches="tight", pad_inches=0.02, fname=f"{OUT}/tradeoff.pdf")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    confusion()
    energy()
    tradeoff()
