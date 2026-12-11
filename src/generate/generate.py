"""Synthetic data generator (ADR 0004).

Responsibility: generate the ten synthetic Parquet tables in data/ from
config/assumptions.yaml, hitting the Phase 2 calibration targets within +/-2% at the
fixed seed. Inputs: assumptions.yaml. Outputs: users, payments, app_events, ai_events,
outcomes, support_costs, experiment_assignments, nudges, merchants,
lending_applications as Parquet files in data/.

All data is synthetic and illustrative (R1/R3); no PII (R4, ADR 0003).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from src.config import load_assumptions

DATA_DIR = pathlib.Path(__file__).resolve().parents[2] / "data"

FEATURE_ID = "upi_help_assistant"
ANCHOR_START = pd.Timestamp("2025-01-01")
ANCHOR_DAYS = 31  # anchor month = January 2025


def generate_all(seed: int | None = None, data_dir: pathlib.Path | None = None) -> dict:
    """Generate every table and write Parquet. Returns a summary dict of row counts."""
    a = load_assumptions()
    rng = np.random.default_rng(a["seed"] if seed is None else seed)
    out_dir = data_dir or DATA_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    users = _gen_users(a, rng)
    payments = _gen_payments(a, rng, users)
    help_journeys = _select_help_journeys(a, rng, payments)
    experiment_assignments = _gen_experiment_assignments(a, rng, users)
    ai_events = _gen_ai_events(a, rng, help_journeys)
    outcomes = _gen_outcomes(a, rng, help_journeys, experiment_assignments)
    payments = _add_retention_transactions(a, rng, payments, help_journeys)
    app_events = _gen_app_events(a, rng, users, payments, help_journeys)
    support_costs = _gen_support_costs(a)
    nudges = _gen_nudges(a, rng, payments)
    merchants, lending = _gen_lending(a, rng)

    tables = {
        "users": users,
        "payments": payments,
        "app_events": app_events,
        "ai_events": ai_events,
        "outcomes": outcomes,
        "support_costs": support_costs,
        "experiment_assignments": experiment_assignments,
        "nudges": nudges,
        "merchants": merchants,
        "lending_applications": lending,
    }
    for name, df in tables.items():
        df.to_parquet(out_dir / f"{name}.parquet", index=False)
    return {name: len(df) for name, df in tables.items()}


# --- users -------------------------------------------------------------------

def _gen_users(a: dict, rng: np.random.Generator) -> pd.DataFrame:
    n = int(a["volume"]["monthly_users"])
    segs = list(a["user_segments"])
    seg_p = [a["user_segments"][s] for s in segs]
    langs = a["language"]
    lang_p = a["language_share"]
    tiers = a["city_tier"]
    tier_p = a["city_tier_share"]
    return pd.DataFrame({
        "user_id": [f"u{i}" for i in range(n)],
        "user_segment": rng.choice(segs, size=n, p=seg_p),
        "tenure_band": rng.choice(a["tenure_bands"], size=n, p=a["tenure_share"]),
        "platform": rng.choice(["android", "ios"], size=n, p=[a["platform"]["android"], a["platform"]["ios"]]),
        "app_version": rng.choice(["3.1", "3.2", "3.3", "3.4"], size=n),
        "language": rng.choice(langs, size=n, p=lang_p),
        "city_tier": rng.choice(tiers, size=n, p=tier_p),
    })


# --- payments ----------------------------------------------------------------

def _gen_payments(a: dict, rng: np.random.Generator, users: pd.DataFrame) -> pd.DataFrame:
    n = int(a["volume"]["monthly_payment_attempts"])
    # Attempts are distributed across segments with a weight (power users transact more).
    seg_weights = {"new": 1.0, "returning": 2.0, "power": 5.0}
    segs = list(a["user_segments"])
    w = np.array([a["user_segments"][s] * seg_weights[s] for s in segs])
    attempt_seg = rng.choice(segs, size=n, p=w / w.sum())
    # Pick a specific user within each attempt's segment (vectorised per segment).
    user_pool = {s: users[users.user_segment == s]["user_id"].to_numpy() for s in segs}
    user_id = np.empty(n, dtype=object)
    for s in segs:
        m = attempt_seg == s
        user_id[m] = user_pool[s][rng.integers(len(user_pool[s]), size=m.sum())]
    # Status: success (success_rate), failed, pending.
    succ = a["volume"]["success_rate"]
    fail_of_nonsucc = a["volume"]["failed_rate_of_nonsuccess"]
    status = rng.choice(
        ["success", "failed", "pending"], size=n,
        p=[succ, (1 - succ) * fail_of_nonsucc, (1 - succ) * (1 - fail_of_nonsucc)],
    )
    is_nonsuccess = status != "success"
    reasons = list(a["failure_reasons"])
    reason_p = [a["failure_reasons"][r] for r in reasons]
    failure_reason = np.array([""] * n, dtype=object)
    failure_reason[is_nonsuccess] = rng.choice(reasons, size=is_nonsuccess.sum(), p=reason_p)
    bands = a["amount_bands"]
    band_p = a["amount_band_share"]
    amount_band = rng.choice(bands, size=n, p=band_p)
    ts = ANCHOR_START + pd.to_timedelta(rng.uniform(0, ANCHOR_DAYS, size=n), unit="D")
    # Every attempt is a journey root (ADR 0001); help may attach later.
    journey_id = np.array([f"j{i}" for i in range(n)], dtype=object)
    return pd.DataFrame({
        "payment_id": [f"p{i}" for i in range(n)],
        "user_id": user_id,
        "journey_id": journey_id,
        "ts": ts,
        "status": status,
        "failure_reason_code": failure_reason,
        "amount_band": amount_band,
    })


def _select_help_journeys(a: dict, rng: np.random.Generator, payments: pd.DataFrame) -> pd.DataFrame:
    """The failed/pending screens whose users open the assistant (~help_entry_rate)."""
    nonsuccess = payments[payments.status.isin(["failed", "pending"])]
    n_help = int(round(len(nonsuccess) * a["volume"]["help_entry_rate"]))
    idx = rng.choice(nonsuccess.index.to_numpy(), size=n_help, replace=False)
    return nonsuccess.loc[idx].reset_index(drop=True)


# --- AI events ---------------------------------------------------------------

def _gen_ai_events(a: dict, rng: np.random.Generator, journeys: pd.DataFrame) -> pd.DataFrame:
    intents = a["intents"]
    intent_p = a["intent_share"]
    n_j = len(journeys)
    intent = rng.choice(intents, size=n_j, p=intent_p)
    # Turns per conversation: Poisson with the intent mean, at least one turn.
    turns_mean = a["turns_mean_per_intent"]
    n_turns = np.array([
        max(1, int(rng.poisson(turns_mean[i]))) for i in intent
    ])
    total_turns = int(n_turns.sum())
    journey_col = np.repeat(journeys["journey_id"].to_numpy(), n_turns)
    intent_col = np.repeat(intent, n_turns)
    tier = np.array([""] * total_turns, dtype=object)
    # Route each turn's tier from the intent's routing distribution (baseline "no policy").
    for it in intents:
        m = intent_col == it
        dist = a["routing"][it]
        tiers = list(dist)
        tier[m] = rng.choice(tiers, size=m.sum(), p=[dist[t] for t in tiers])
    # Tokens and derived cost.
    tm = a["tokens_mean"]
    price = a["price_per_1k_inr"]
    cache_factor = a["cached_token_price_factor"]
    input_tok = np.zeros(total_turns, dtype=int)
    output_tok = np.zeros(total_turns, dtype=int)
    cached_tok = np.zeros(total_turns, dtype=int)
    for t in a["model_tiers"]:
        m = tier == t
        input_tok[m] = np.maximum(1, rng.poisson(tm[t]["input"], size=m.sum()))
        output_tok[m] = np.maximum(1, rng.poisson(tm[t]["output"], size=m.sum()))
        cached_tok[m] = np.maximum(0, rng.poisson(tm[t]["cached"], size=m.sum()))
    retry_count = rng.binomial(1, a["retry"]["retry_rate"], size=total_turns)
    retry_count += rng.binomial(1, a["retry"]["retry_rate"] * 0.2, size=total_turns)
    cost_inr = np.round(
        (input_tok * _price(tier, price) + output_tok * _price(tier, price)
         + cached_tok * _price(tier, price) * cache_factor) / 1000.0
        * (1 + a["retry"]["retry_overhead"] * retry_count), 2
    )
    latency_ms = np.maximum(
        50,
        rng.normal(np.array([a["latency_ms_mean"][t] for t in tier]), 0.3 * np.array([a["latency_ms_mean"][t] for t in tier])).astype(int),
    )
    turn_number = np.concatenate([np.arange(1, k + 1) for k in n_turns])
    return pd.DataFrame({
        "journey_id": journey_col,
        "feature_id": FEATURE_ID,
        "turn_number": turn_number,
        "intent": intent_col,
        "model_tier": tier,
        "input_tokens": input_tok,
        "output_tokens": output_tok,
        "cached_tokens": cached_tok,
        "cost_inr": cost_inr,
        "latency_ms": latency_ms,
        "retry_count": retry_count,
    })


def _price(tiers: np.ndarray, price_map: dict) -> np.ndarray:
    return np.array([price_map[t] for t in tiers], dtype=float)


# --- outcomes -----------------------------------------------------------------

def _gen_outcomes(a: dict, rng: np.random.Generator, journeys: pd.DataFrame,
                  experiment_assignments: pd.DataFrame) -> pd.DataFrame:
    n = len(journeys)
    o = a["outcomes"]
    outcome = rng.choice(
        ["resolved", "escalated", "abandoned"], size=n,
        p=[o["resolved_rate"], o["escalation_rate"], o["abandonment_rate"]],
    )
    # repeat_contact only applies to resolved; still_resolved = resolved and not repeated.
    resolved = outcome == "resolved"
    repeat = np.zeros(n, dtype=bool)
    repeat[resolved] = rng.random(resolved.sum()) < (o["repeat_contact_rate_7d"] / o["resolved_rate"])
    still_resolved = resolved & ~repeat
    # 24h recovery depends on the user's experiment arm: treatment lifts it by the MDE.
    variant = (
        journeys[["user_id"]]
        .merge(experiment_assignments[["user_id", "variant"]], on="user_id", how="left")["variant"]
        .fillna("control")
    )
    control = a["experiment"]["control_recovery"]
    lift = a["experiment"]["treatment_recovery_lift"]
    p_recovery = np.where((variant == "treatment").to_numpy(), control + lift, control)
    recovered = rng.random(n) < p_recovery
    return pd.DataFrame({
        "journey_id": journeys["journey_id"].to_numpy(),
        "outcome": outcome,
        "recovered_24h": recovered,
        "repeat_contact_7d": repeat,
        "still_resolved_7d": still_resolved,
    })


def _add_retention_transactions(
    a: dict, rng: np.random.Generator, payments: pd.DataFrame, help_journeys: pd.DataFrame,
) -> pd.DataFrame:
    """Add follow-up (D30) transactions so retention is computable. The help lift is a
    config value and documented as assumed, not discovered (R6/R14). Each retained user
    gets 1..k follow-up transactions in the month after the anchor month."""
    help_users = set(help_journeys["user_id"])
    failed_users = set(payments[payments.status.isin(["failed", "pending"])]["user_id"])
    nonhelp_users = failed_users - help_users
    r = a["retention"]
    p_help = r["d30_retention_control"] + r["d30_retention_help_lift"]
    frames = []
    base_pid = 10_000_000
    for uid_set, p_retain in ((help_users, p_help), (nonhelp_users, r["d30_retention_control"])):
        uids = np.array(sorted(uid_set))
        retained = uids[rng.random(len(uids)) < p_retain]
        counts = 1 + rng.poisson(0.5, size=len(retained))  # retained users transact at least once
        fu_user = np.repeat(retained, counts)
        fu_ts = ANCHOR_START + pd.to_timedelta(rng.uniform(31, 60, size=len(fu_user)), unit="D")
        fu_status = rng.choice(["success", "failed", "pending"], size=len(fu_user), p=[0.85, 0.10, 0.05])
        fu_band = rng.choice(a["amount_bands"], size=len(fu_user), p=a["amount_band_share"])
        frames.append(pd.DataFrame({
            "payment_id": [f"p{base_pid + i}" for i in range(len(fu_user))],
            "user_id": fu_user,
            "journey_id": [f"jfu{i}" for i in range(len(fu_user))],
            "ts": fu_ts,
            "status": fu_status,
            "failure_reason_code": np.where(fu_status == "success", "", "OTHER"),
            "amount_band": fu_band,
        }))
        base_pid += len(fu_user)
    return pd.concat([payments, *frames], ignore_index=True)


# --- app_events ---------------------------------------------------------------

def _gen_app_events(
    a: dict, rng: np.random.Generator, users: pd.DataFrame,
    payments: pd.DataFrame, help_journeys: pd.DataFrame,
) -> pd.DataFrame:
    # session_start: ~1.8 + 1 sessions per user (vectorised).
    sess_counts = rng.poisson(1.8, size=len(users)) + 1
    sess_user = pd.Series(np.repeat(users["user_id"].to_numpy(), sess_counts))
    sess_platform = pd.Series(np.repeat(users["platform"].to_numpy(), sess_counts))
    n_sess = len(sess_user)
    sess = pd.DataFrame({
        "event_id": [f"e{i}" for i in range(n_sess)],
        "journey_id": "",
        "user_id": sess_user.to_numpy(),
        "event_name": "session_start",
        "ts": ANCHOR_START + pd.to_timedelta(rng.uniform(0, ANCHOR_DAYS, size=n_sess), unit="D"),
        "properties": ('{"platform":"' + sess_platform + '"}').to_numpy(),
    })
    # payment events: one per attempt.
    pev = pd.DataFrame({
        "event_id": [f"e{n_sess + i}" for i in range(len(payments))],
        "journey_id": payments["journey_id"].to_numpy(),
        "user_id": payments["user_id"].to_numpy(),
        "event_name": ("payment_" + payments["status"].astype(str)).to_numpy(),
        "ts": payments["ts"].to_numpy(),
        "properties": ('{"reason_code":"' + payments["failure_reason_code"].astype(str)
                       + '","amount_band":"' + payments["amount_band"].astype(str) + '"}').to_numpy(),
    })
    # help_opened: one per help journey.
    base = n_sess + len(payments)
    help_ts = (help_journeys["ts"]
               + pd.to_timedelta(rng.uniform(0, 2, size=len(help_journeys)), unit="m"))
    hop = pd.DataFrame({
        "event_id": [f"e{base + i}" for i in range(len(help_journeys))],
        "journey_id": help_journeys["journey_id"].to_numpy(),
        "user_id": help_journeys["user_id"].to_numpy(),
        "event_name": "help_opened",
        "ts": help_ts.to_numpy(),
        "properties": "{}",
    })
    return pd.concat([sess, pev, hop], ignore_index=True)


# --- support_costs -------------------------------------------------------------

def _gen_support_costs(a: dict) -> pd.DataFrame:
    sc = a["support_costs"]
    return pd.DataFrame({
        "month": ["2025-01"],
        "human_cost_per_contact": [sc["human_cost_per_contact"]],
        "escalated_case_cost": [sc["escalated_case_cost"]],
        "escalation_overhead_cost": [sc["escalation_overhead_cost"]],
        "contact_propensity": [sc["contact_propensity"]],
    })


# --- experiment assignments ----------------------------------------------------

def _gen_experiment_assignments(a: dict, rng: np.random.Generator, users: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "user_id": users["user_id"].to_numpy(),
        "experiment_id": "help_assistant_ab",
        "variant": rng.choice(["control", "treatment"], size=len(users), p=[0.5, 0.5]),
        "ts": ANCHOR_START,
    })


# --- nudges --------------------------------------------------------------------

def _gen_nudges(a: dict, rng: np.random.Generator, payments: pd.DataFrame) -> pd.DataFrame:
    """Settle-nudge campaign rows with an assumed recovery effect (Phase 7 attribution)."""
    failed = payments[payments.status == "failed"]
    n = a["nudge"]
    nudge = failed.sample(frac=n["send_fraction"], random_state=int(a["seed"]))
    holdout = rng.random(len(nudge)) < n["holdout_fraction"]
    opened = np.where(holdout, False, rng.random(len(nudge)) < n["open_rate"])
    recovered = rng.random(len(nudge)) < (n["base_recovery"] + n["opened_lift"] * opened)
    return pd.DataFrame({
        "user_id": nudge["user_id"].to_numpy(),
        "journey_id": nudge["journey_id"].to_numpy(),
        "sent_ts": nudge["ts"].to_numpy(),
        "holdout_flag": holdout,
        "opened": opened,
        "recovered": recovered,
    })


# --- lending -------------------------------------------------------------------

def _gen_lending(a: dict, rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    segs = a["lending_segments"]
    flat_cost = a["lending_ai_check_cost_inr"]
    merchant_rows = []
    app_rows = []
    mid = 0
    for key, s in segs.items():
        n_merchants = int(s["merchants"])
        n_eligible = int(n_merchants * s["eligible_share"])
        for i in range(n_merchants):
            merchant_rows.append((f"m{mid + i}", key, i < n_eligible))
        # applications = eligible merchants; deterministic completion/approval funnel.
        n_completed = int(n_eligible * s["completion_rate"])
        n_approved = int(n_completed * s["approval_rate"])
        for i in range(n_eligible):
            completed = i < n_completed
            approved = completed and (i < n_approved)
            app_rows.append((f"m{mid + i}", True, completed, approved,
                             s["ticket_inr"] if approved else 0.0, flat_cost))
        mid += n_merchants
    merchants = pd.DataFrame(merchant_rows, columns=["merchant_id", "segment", "eligible_flag"])
    lending = pd.DataFrame(app_rows, columns=[
        "merchant_id", "started", "completed", "approved", "ticket_inr", "ai_check_cost_inr",
    ])
    return merchants, lending


if __name__ == "__main__":
    summary = generate_all()
    for name, count in summary.items():
        print(f"{name}: {count} rows")
