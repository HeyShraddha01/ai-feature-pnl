"""Streamlit dashboard — a one-look story (Part B, ADR 0014).

Screen 1 answers the whole project in 30 seconds: banner, a generated verdict, five KPI
cards, the funnel with its biggest drop-off annotated, "where the money leaks", and the
top three roadmap items. Detail sits in tabs below, each named as a question. All data is
synthetic and labelled; the P&L is incremental vs a no-AI baseline (ADR 0013).
"""
from __future__ import annotations

import pathlib

import pandas as pd
import plotly.express as px
import streamlit as st

from app import narrative, theme
from src.config import load_assumptions, load_policies, load_slos
from src.experiment.attribution import attribute_nudge
from src.experiment.readout import experiment_readout
from src.export.roadmap import rice_table
from src.metrics.funnel import funnel_table
from src.metrics.retention import d30_retention
from src.metrics.slo import slo_statuses
from src.simulate.replay import compare_policies, replay_under_policy
from src.sizing.segments import recommendation

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
TABLES = ("users", "payments", "app_events", "ai_events", "outcomes",
          "support_costs", "experiment_assignments", "nudges", "merchants",
          "lending_applications")

REPO = "https://github.com/HeyShraddha01/ai-feature-pnl"


def _ensure_data() -> None:
    if all((DATA / f"{n}.parquet").exists() for n in TABLES):
        return
    with st.spinner("Generating synthetic data on first load (fixed seed)…"):
        from src.generate.generate import generate_all
        generate_all()


@st.cache_data(show_spinner=False)
def _load() -> dict:
    return {n: pd.read_parquet(DATA / f"{n}.parquet") for n in TABLES}


@st.cache_data(show_spinner=False)
def _screen1() -> dict:
    d = _load()
    a = load_assumptions()
    slos = load_slos()
    s = narrative.compute_screen1(d, a, slos)
    s["scorecard"] = narrative.scorecard(d)
    s["lending"] = narrative.lending(a)
    return s


# --------------------------------------------------------------------------- helpers

def _next_actions(s: dict):
    rice = rice_table().sort_values("score", ascending=False).head(3)
    why = {
        "AI explanation plus one-tap safe retry":
            f"{s['recovery_pct']:.0%} of failed payments recover within 24 h today — this is the primary lever.",
        "Loop detection plus human handoff":
            f"{s['loop_share']:.0%} of conversations loop — handing them off cuts the cost tail.",
        "Push nudge when a pending payment settles":
            "the holdout attributes ~59 extra recoveries per 1,000 nudges (last-touch claims 263).",
        "Tiered model routing by intent":
            f"{s['wrong_tier']:.0%} of simple status lookups hit the expensive top model.",
        "Hindi and regional-language answers":
            "first-time users on low-end phones need plain-language answers.",
        "AI document check in lending onboarding":
            "pharmacies disburse ₹3,000 per ₹1 of AI check cost — the most efficient segment.",
    }
    out = []
    for _, row in rice.iterrows():
        out.append((row["item"], row["score"], why.get(row["item"], "")))
    return out


def _funnel_hero(s: dict):
    funnel = s["funnel"]
    long = funnel.melt(id_vars="platform",
                       value_vars=["failed_pending", "help_entries", "resolved_7d", "recovered_24h"],
                       var_name="step", value_name="users")
    fig = px.bar(long, x="step", y="users", color="platform", barmode="group",
                 color_discrete_sequence=[theme.BLUE, theme.GREY])
    fig.update_layout(title="Most users who leave do so before the first answer",
                      xaxis_title=None, yaxis_title="users per month",
                      legend_title="platform", margin=dict(t=60, b=40))
    # Annotate the biggest drop-off (largest absolute fall between consecutive steps).
    steps = ["failed_pending", "help_entries", "resolved_7d", "recovered_24h"]
    totals = funnel[steps].sum()
    drops = [totals[steps[i]] - totals[steps[i + 1]] for i in range(len(steps) - 1)]
    i = int(max(range(len(drops)), key=lambda k: drops[k]))
    fig.add_annotation(x=steps[i], y=totals[steps[i]],
                       text=f"−{drops[i]:,.0f} users leave here", showarrow=True,
                       arrowhead=2, yshift=20, font=dict(color=theme.BREACH))
    return fig


def _leak_chart(d: dict):
    ai = d["ai_events"]
    cj = ai.groupby("intent").cost_inr.sum().sort_values()
    labels = [narrative.INTENT_LABEL.get(i, i) for i in cj.index]
    fig = px.bar(x=cj.values, y=labels, orientation="h",
                 color_discrete_sequence=[theme.CONTEXT])
    fig.update_traces(marker_color=[theme.ACCENT if i == cj.index[-1] else theme.CONTEXT
                                    for i in cj.index])
    fig.update_layout(title="The money leaks in repeated/unclear and dispute conversations",
                      xaxis_title="AI cost (₹ / month)", yaxis_title=None,
                      showlegend=False, margin=dict(t=60))
    return fig


# --------------------------------------------------------------------------- Screen 1

def _banner():
    st.markdown(
        "<div style='background:#1F3A5F;color:#fff;padding:8px 16px;border-radius:6px;"
        "font-size:0.9rem'>Portfolio project · All data synthetic and illustrative · "
        "No company data · No affiliation implied</div>",
        unsafe_allow_html=True,
    )


def _screen1_view(s: dict, d: dict):
    _banner()
    st.markdown(f"### {s['verdict']}")

    # KPI strip — five cards.
    c = st.columns(5)
    c[0].metric("24 h payment recovery", f"{s['recovery_pct']:.1%}",
                f"target {s['recovery_target']:.0%}", delta_color="normal")
    c[1].metric("D30 retention (help vs no help)",
                f"{s['ret_help']:.1%} vs {s['ret_non_help']:.1%}",
                f"{s['ret_lift']:+.1%} · assumed", delta_color="off")
    c[2].metric("Cost per resolved outcome", f"₹{s['cost_per_resolved']:.1f}",
                f"target ≤ ₹{s['cost_target']:.0f}", delta_color="inverse")
    c[3].metric("Incremental net margin / month", f"₹{s['margin']:,.0f}",
                "break-even at ₹0", delta_color="normal")
    green = int((s["slo_status"].status == "green").sum())
    amber = int((s["slo_status"].status == "amber").sum())
    red = int((s["slo_status"].status == "red").sum())
    c[4].metric("SLO health", f"{green}G / {amber}A / {red}R",
                f"{theme.STATUS_ICON['green']} {theme.STATUS_ICON['amber']} {theme.STATUS_ICON['red']}",
                delta_color="off")

    st.markdown("---")

    # Two-column row: funnel hero + cost leak.
    left, right = st.columns(2)
    with left:
        st.plotly_chart(_funnel_hero(s), width="stretch", key="funnel_hero_main")
    with right:
        st.plotly_chart(_leak_chart(d), width="stretch", key="leak_main")

    st.markdown("---")

    # What I'd do next.
    st.markdown("**What I'd do next** (top three by RICE)")
    for item, score, why in _next_actions(s):
        st.markdown(f"- **{item}** — {why} *(RICE {score:,.0f})*")

    st.markdown("---")
    st.caption(
        f"[GitHub repo]({REPO}) · [ADR index]({REPO}/tree/main/docs/adr) · "
        f"[PRD]({REPO}/tree/main/docs/09_PRD.md) · DAU/MAU {s['dau_mau']:.3f}"
    )


# --------------------------------------------------------------------------- detail tabs

def _tab_dropoff(d):
    st.markdown("#### Where do users drop off?")
    funnel = funnel_table(d["payments"], d["outcomes"], d["users"])
    st.dataframe(funnel, width="stretch")
    st.plotly_chart(_funnel_hero(_screen1()), width="stretch", key="funnel_hero_tab")


def _tab_come_back(d):
    st.markdown("#### Do helped users come back?")
    ret = d30_retention(d["payments"], d["outcomes"])
    st.dataframe(ret, width="stretch")
    st.warning("The D30 gap between help and non-help is an **assumed** config value "
               "(R6): help users self-select, so this is not a causal effect. A "
               "real cohort heatmap would split by signup week — the synthetic data "
               "models a single anchor month.")
    s = _screen1()
    st.metric("Assistant DAU/MAU", f"{s['dau_mau']:.3f}")


def _tab_worth(d, a):
    st.markdown("#### Is it worth what it costs?")
    from src.metrics.pnl import pnl_table, baseline_model, worked_example
    we = worked_example()
    pnl = pnl_table(d["ai_events"], d["outcomes"], d["support_costs"],
                    a["economics"]["fixed_tooling_cost"])
    sc = a["support_costs"]
    base = baseline_model(len(d["outcomes"]), int(d["outcomes"].still_resolved_7d.sum()),
                          sc["human_cost_per_contact"],
                          float((d["outcomes"].outcome == "escalated").mean()),
                          sc["escalated_case_cost"], sc["contact_propensity"])
    st.markdown("**Simple vs full (incremental vs a no-AI baseline, ADR 0013)**")
    st.dataframe(pd.DataFrame({
        "view": ["Simple (Brief §7.2)", "Full (incremental)"],
        "net margin (₹)": [we["net_margin"], pnl["net_margin"]],
    }), width="stretch")
    st.caption(f"No-AI baseline total: ₹{base['total']:,.0f} (simple contacts "
               f"₹{base['human_simple']:,.0f} + escalated cases ₹{base['human_escalated']:,.0f}).")
    st.markdown("**Break-even contact propensity**")
    propensity = st.slider("What share of resolved users would otherwise call support?",
                           0.3, 1.0, float(sc["contact_propensity"]), 0.05)
    from src.metrics.pnl import unit_model
    m = unit_model(len(d["outcomes"]),
                   float(d["ai_events"].cost_inr.sum()) / len(d["outcomes"]),
                   int(d["outcomes"].still_resolved_7d.sum()),
                   sc["human_cost_per_contact"],
                   float((d["outcomes"].outcome == "escalated").mean()),
                   sc["escalation_overhead_cost"], propensity,
                   a["economics"]["fixed_tooling_cost"])
    st.metric("Net margin at this propensity", f"₹{m['net_margin']:,.0f}")


def _tab_cost(d, slos, policies):
    st.markdown("#### How do we keep cost in check?")
    ai, outcomes = d["ai_events"], d["outcomes"]
    cap = st.number_input("Global token cap (P1)", min_value=500, max_value=10000,
                          value=int(policies["simulation"]["global_token_cap"]), step=500)
    cfg = policies.copy()
    cfg["simulation"]["global_token_cap"] = int(cap)
    cmp = compare_policies(ai, outcomes, cfg)
    st.markdown("**P0 / P1 / P2 simulation (identical conversations)**")
    st.dataframe(cmp.round(2), width="stretch")
    base = replay_under_policy(ai, outcomes, "P2", cfg)
    metrics = {
        "cost_per_resolved": float(base.new_cost.sum()) / int(base.still_resolved_7d.sum()),
        "resolution_rate_7d": float(base.still_resolved_7d.mean()),
        "recovery_24h": float(base.recovered_24h.mean()),
        "repeat_contact_rate": float(base.repeat_contact_7d.sum()) / max(int((base.outcome == "resolved").sum()), 1),
        "share_capped": float(base.capped.mean()),
    }
    status = slo_statuses(metrics, slos)
    st.markdown("**SLO status under P2**")
    for _, row in status.iterrows():
        icon = theme.STATUS_ICON[row.status]
        st.markdown(f"{icon} **{row.name}** — {row.status} (value {row.value}, target {row.target})")
    st.caption("Policy table lives in config/policies.yaml (PM-owned).")


def _tab_prove(d, slos, a):
    st.markdown("#### How would we prove it?")
    planted = a["experiment"]["treatment_recovery_lift"]
    readout = experiment_readout(d["outcomes"], d["payments"], d["experiment_assignments"],
                                 d["ai_events"], slos)
    st.warning("**Known-answer test:** the effect is planted via config "
               f"(treatment_recovery_lift = +{planted:.0%}) to validate the readout "
               "pipeline — not a discovered result.")
    diff = readout["primary"]["diff"]
    lo, hi = readout["primary"]["ci"]
    st.metric("Decision", readout["decision"], readout["reason"])
    st.metric("24h recovery: control vs treatment",
              f"{readout['primary']['p1']:.3f} vs {readout['primary']['p2']:.3f}",
              f"planted +{planted:.0%} vs recovered {diff:+.3%} (CI {lo:+.3f}…{hi:+.3f})")
    attrib = attribute_nudge(d["nudges"])
    st.markdown("**Last-touch vs holdout attribution (per 1,000 nudges)**")
    st.dataframe(pd.DataFrame([attrib]), width="stretch")
    st.caption("Last-touch over-credits ~4× because it counts recoveries that would have happened anyway.")


def _tab_lending(a):
    st.markdown("#### Where should lending go next?")
    sizing = narrative.lending(a)
    st.dataframe(sizing, width="stretch")
    st.info(recommendation(sizing))


def _tab_built():
    st.markdown("#### How was this built?")
    adr_dir = pathlib.Path(__file__).resolve().parents[1] / "docs" / "adr"
    rows = []
    for p in sorted(adr_dir.glob("*.md")):
        head = p.read_text().split("\n", 2)
        title = head[0].lstrip("# ").strip() if head else p.stem
        commit = ""
        status = ""
        for line in head:
            if line.startswith("Status:"):
                status = line.split(":", 1)[1].strip()
            if line.startswith("Phase:"):
                commit = line.strip()
        rows.append((title, status, commit))
    st.dataframe(pd.DataFrame(rows, columns=["ADR", "Status", "Phase/Commit"]), width="stretch")
    st.caption("Architecture: config → generate → metrics/sql → simulate/experiment/sizing → export → dashboard "
               "(see docs/ARCHITECTURE.md).")


# --------------------------------------------------------------------------- main

def main() -> None:
    st.set_page_config(page_title="AI Feature P&L", layout="wide",
                       page_icon="📊")
    _ensure_data()
    d = _load()
    a = load_assumptions()
    slos = load_slos()
    policies = load_policies()
    s = _screen1()

    _screen1_view(s, d)

    st.markdown("### Details")
    tabs = st.tabs([
        "Where do users drop off?",
        "Do helped users come back?",
        "Is it worth what it costs?",
        "How do we keep cost in check?",
        "How would we prove it?",
        "Where should lending go next?",
        "How was this built?",
    ])
    with tabs[0]:
        _tab_dropoff(d)
    with tabs[1]:
        _tab_come_back(d)
    with tabs[2]:
        _tab_worth(d, a)
    with tabs[3]:
        _tab_cost(d, slos, policies)
    with tabs[4]:
        _tab_prove(d, slos, a)
    with tabs[5]:
        _tab_lending(a)
    with tabs[6]:
        _tab_built()


if __name__ == "__main__":
    main()
