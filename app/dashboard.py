"""Streamlit dashboard — the funnel-first demo surface (Phase 10, ADR 0009).

Responsibility: show the payment funnel, retention, feature P&L, SLOs/policies,
experiment readout and lending sizing from the synthetic data. Inputs: data/*.parquet
and the config modules. Outputs: an interactive dashboard. Every tab is labelled
"Synthetic, illustrative".
"""
from __future__ import annotations

import pathlib

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import load_assumptions, load_policies, load_slos
from src.experiment.attribution import attribute_nudge
from src.experiment.readout import experiment_readout
from src.metrics.engagement import dau_mau
from src.metrics.funnel import funnel_table
from src.metrics.retention import d30_retention
from src.metrics.scorecard import kpi_scorecard
from src.metrics.slo import slo_statuses
from src.simulate.replay import compare_policies, replay_under_policy
from src.sizing.segments import recommendation, segment_sizing

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
SYNTH = "**Synthetic, illustrative** — nothing here is real or company data."


@st.cache_data
def load():
    names = ("users", "payments", "app_events", "ai_events", "outcomes",
             "support_costs", "experiment_assignments", "nudges", "merchants",
             "lending_applications")
    return {n: pd.read_parquet(DATA / f"{n}.parquet") for n in names}


def main() -> None:
    st.set_page_config(page_title="AI Feature P&L", layout="wide")
    st.title("AI Feature P&L — UPI Consumer Payments")
    st.caption(SYNTH)
    d = load()
    a = load_assumptions()
    slos = load_slos()
    policies = load_policies()

    tabs = st.tabs(["Funnel", "Retention", "Feature P&L", "SLOs and Policies",
                    "Experiment", "Lending sizing"])

    with tabs[0]:
        _funnel(d)
    with tabs[1]:
        _retention(d)
    with tabs[2]:
        _pnl(d)
    with tabs[3]:
        _slos_and_policies(d, slos, policies)
    with tabs[4]:
        _experiment(d, slos)
    with tabs[5]:
        _lending(a)


def _funnel(d):
    st.header("Funnel — Synthetic, illustrative")
    funnel = funnel_table(d["payments"], d["outcomes"], d["users"])
    st.dataframe(funnel, width="stretch")
    long = funnel.melt(id_vars="platform", value_vars=["failed_pending", "help_entries",
                                                       "resolved_7d", "recovered_24h"],
                       var_name="step", value_name="users")
    fig = px.bar(long, x="step", y="users", color="platform", barmode="group",
                 title="Payment funnel: failed/pending → help → resolved → recovered")
    st.plotly_chart(fig, width="stretch")


def _retention(d):
    st.header("Retention — Synthetic, illustrative")
    ret = d30_retention(d["payments"], d["outcomes"])
    st.dataframe(ret, width="stretch")
    st.warning("The D30 gap between help and non-help is an **assumed** config value "
               "(R6): help users self-select, so this is not a causal effect.")
    dau = dau_mau(d["app_events"])
    st.metric("Assistant DAU/MAU", dau["dau_mau_ratio"])


def _pnl(d):
    st.header("Feature P&L — Synthetic, illustrative")
    sc = kpi_scorecard(d["payments"], d["app_events"], d["ai_events"],
                       d["outcomes"], d["support_costs"])
    econ = sc[sc.category == "Economics"]
    st.dataframe(econ[["metric", "value", "note"]], width="stretch")
    st.caption("Incremental view vs a no-AI baseline (ADR 0013): value = resolved × "
               "propensity × ₹60, escalation = escalated × overhead. The brief's simple "
               "worked example (no escalation) stays ₹21,00,000 net margin — see 05_unit_economics.md.")


def _slos_and_policies(d, slos, policies):
    st.header("SLOs and Policies — Synthetic, illustrative")
    ai, outcomes = d["ai_events"], d["outcomes"]
    # Editable global token cap that re-runs the simulation.
    cap = st.number_input("Global token cap (P1)", min_value=500, max_value=10000,
                          value=int(policies["simulation"]["global_token_cap"]), step=500)
    cfg = policies.copy()
    cfg["simulation"]["global_token_cap"] = int(cap)
    cmp = compare_policies(ai, outcomes, cfg)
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
    st.dataframe(status, width="stretch")
    st.caption("Policy table lives in config/policies.yaml (PM-owned).")


def _experiment(d, slos):
    st.header("Experiment — Synthetic, illustrative")
    planted = load_assumptions()["experiment"]["treatment_recovery_lift"]
    readout = experiment_readout(d["outcomes"], d["payments"], d["experiment_assignments"],
                                 d["ai_events"], slos)
    st.warning(
        "**Known-answer test:** the effect is planted via config "
        f"(treatment_recovery_lift = +{planted:.0%}) to validate the readout pipeline — "
        "not a discovered result."
    )
    diff = readout["primary"]["diff"]
    lo, hi = readout["primary"]["ci"]
    st.metric("Decision", readout["decision"], readout["reason"])
    st.metric("24h recovery: control vs treatment",
              f"{readout['primary']['p1']:.3f} vs {readout['primary']['p2']:.3f}")
    st.caption(
        f"Planted +{planted:.0%} vs recovered {diff:+.3%} "
        f"(CI {lo:+.3f}…{hi:+.3f}) — recovered within CI: {lo <= planted <= hi}"
    )
    attrib = attribute_nudge(d["nudges"])
    st.dataframe(pd.DataFrame([attrib]), width="stretch")
    st.caption("Last-touch over-credits vs the holdout baseline (also a known-answer test) — see 07.")


def _lending(a):
    st.header("Lending sizing — Synthetic, illustrative")
    sizing = segment_sizing(a["lending_segments"], a["lending_ai_check_cost_inr"])
    st.dataframe(sizing, width="stretch")
    st.info(recommendation(sizing))


if __name__ == "__main__":
    main()
