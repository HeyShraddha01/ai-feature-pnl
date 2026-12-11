"""Deck charts (Phase 10): ten PNGs for the 10-slide presentation.

Responsibility: render the ten slides as PNGs with the synthetic label. Inputs:
data/*.parquet and the metric/simulate modules. Outputs: outputs/charts/slide_*.png.
"""
from __future__ import annotations

import os
import pathlib

os.environ.setdefault(
    "MPLCONFIGDIR", str(pathlib.Path(__file__).resolve().parents[2] / ".mplconfig")
)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from src.config import load_assumptions, load_policies  # noqa: E402
from src.experiment.attribution import attribute_nudge  # noqa: E402
from src.metrics.funnel import funnel_table  # noqa: E402
from src.metrics.retention import d30_retention  # noqa: E402
from src.metrics.scorecard import kpi_scorecard  # noqa: E402
from src.simulate.replay import compare_policies  # noqa: E402
from src.sizing.segments import segment_sizing  # noqa: E402
from src.export.roadmap import rice_table  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "outputs" / "charts"
LABEL = "Synthetic, illustrative"

plt.rcParams.update({"figure.dpi": 110, "font.size": 9})


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.text(0.99, 0.01, LABEL, ha="right", va="bottom", fontsize=7, color="gray")
    # metadata={"Software": None} strips the tEXt chunk so PNGs carry no text metadata.
    fig.savefig(OUT / name, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


def slide_problem():
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.axis("off")
    ax.text(0.05, 0.72, "AI Feature P&L", fontsize=24, weight="bold")
    ax.text(0.05, 0.58, "Is the AI help feature on a failed UPI payment worth what it costs?",
            fontsize=13)
    ax.text(0.05, 0.45, "Every conversation has a real cost; UPI has no fee to cover it.\n"
                        "Finance sees the invoice, product sees usage, nobody joins the two.",
            fontsize=11)
    _save(fig, "01_problem.png")


def slide_funnel(d):
    funnel = funnel_table(d["payments"], d["outcomes"], d["users"])
    steps = ["failed_pending", "help_entries", "resolved_7d", "recovered_24h"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for platform, color in (("android", "#1F3A5F"), ("ios", "#6C8EBF")):
        row = funnel[funnel.platform == platform]
        ax.plot(steps, [row[s].iloc[0] for s in steps], marker="o", label=platform, color=color)
    ax.set_title("Payment funnel: failed/pending → help → resolved → recovered")
    ax.legend()
    _save(fig, "02_funnel.png")


def slide_retention(d):
    ret = d30_retention(d["payments"], d["outcomes"])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(ret.grp, ret.retention_pct, color=["#6C8EBF", "#1F3A5F"])
    ax.set_title("D30 transacting retention (help vs non-help)")
    ax.set_ylabel("% transacting again")
    ax.text(0.5, 0.95, "gap is assumed, not causal", transform=ax.transAxes,
            ha="center", fontsize=8, color="gray")
    _save(fig, "03_retention.png")


def slide_pnl(d):
    sc = kpi_scorecard(d["payments"], d["app_events"], d["ai_events"],
                       d["outcomes"], d["support_costs"]).set_index("metric")
    vals = {"Total AI cost (INR)": sc.loc["Total AI cost (INR)", "value"],
            "Value created (INR, avoided)": sc.loc["Value created (INR, avoided)", "value"],
            "Net margin (INR, incremental)": sc.loc["Net margin (INR, incremental)", "value"]}
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(vals.keys(), vals.values(), color=["#B22222", "#2E8B57", "#1F3A5F"])
    ax.set_title("Feature P&L (incremental vs no-AI baseline)")
    _save(fig, "04_pnl.png")


def slide_concentration(d):
    ai = d["ai_events"]
    cj = ai.groupby("journey_id").cost_inr.sum()
    cj = cj.sort_values(ascending=False)
    share = cj.cumsum() / cj.sum()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(share.values, color="#1F3A5F")
    ax.axvline(int(0.1 * len(cj)), color="red", linestyle="--", label="top 10%")
    ax.set_xlabel("conversations (ranked by cost)")
    ax.set_ylabel("cumulative share of cost")
    ax.set_title("Cost concentration: the top 10% drive ~42% of cost")
    ax.legend()
    _save(fig, "05_concentration.png")


def slide_slos(d, slos):
    from src.metrics.slo import slo_statuses
    from src.simulate.replay import replay_under_policy
    base = replay_under_policy(d["ai_events"], d["outcomes"], "P2", load_policies())
    m = {
        "cost_per_resolved": float(base.new_cost.sum()) / int(base.still_resolved_7d.sum()),
        "resolution_rate_7d": float(base.still_resolved_7d.mean()),
        "recovery_24h": float(base.recovered_24h.mean()),
        "repeat_contact_rate": float(base.repeat_contact_7d.sum()) / max(int((base.outcome == "resolved").sum()), 1),
        "share_capped": float(base.capped.mean()),
    }
    st = slo_statuses(m, slos)
    colors = {"green": "#2E8B57", "amber": "#DAA520", "red": "#B22222"}
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.barh(st.name, st.value, color=[colors[s] for s in st.status])
    ax.set_title("SLO status (P2 policy)")
    _save(fig, "06_slos.png")


def slide_simulation(d):
    cmp = compare_policies(d["ai_events"], d["outcomes"], load_policies())
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(cmp.policy, cmp.cost_per_resolved, color=["#6C8EBF", "#B22222", "#2E8B57"])
    ax.set_title("Cost per resolved outcome under P0 / P1 / P2")
    _save(fig, "07_simulation.png")


def slide_experiment(d, slos):
    from src.experiment.readout import experiment_readout
    readout = experiment_readout(d["outcomes"], d["payments"], d["experiment_assignments"],
                                 d["ai_events"], slos)
    attrib = attribute_nudge(d["nudges"])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(["Control", "Treatment"], [readout["primary"]["p1"], readout["primary"]["p2"]],
           color=["#6C8EBF", "#2E8B57"])
    ax.set_title(f"24h recovery: {readout['decision']} ({readout['reason'][:40]}...)")
    ax.text(0.98, 0.9, f"nudge: last-touch {attrib['last_touch_recovered_per_1000']} vs "
                        f"incremental {attrib['incremental_recovered_per_1000']}/1000",
            transform=ax.transAxes, ha="right", fontsize=8)
    _save(fig, "08_experiment.png")


def slide_lending(a):
    sizing = segment_sizing(a["lending_segments"], a["lending_ai_check_cost_inr"])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(sizing.name, sizing.disbursal_cr, color="#1F3A5F")
    ax.set_title("Lending segment disbursal (cr)")
    ax.set_xticks(range(len(sizing)))
    ax.set_xticklabels(sizing.name, rotation=15, ha="right")
    _save(fig, "09_lending.png")


def slide_roadmap():
    rt = rice_table().sort_values("score", ascending=False)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.barh(rt.item, rt.score, color="#1F3A5F")
    ax.set_title("RICE scores by epic")
    _save(fig, "10_roadmap.png")


def build_all_charts(d: dict, a: dict, slos: dict) -> list[pathlib.Path]:
    slide_problem()
    slide_funnel(d)
    slide_retention(d)
    slide_pnl(d)
    slide_concentration(d)
    slide_slos(d, slos)
    slide_simulation(d)
    slide_experiment(d, slos)
    slide_lending(a)
    slide_roadmap()
    return sorted(OUT.glob("*.png"))
