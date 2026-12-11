"""RICE scores reproduce v2 Brief §13.3 exactly, and every story links to an epic."""
from __future__ import annotations

from src.export.roadmap import EPICS, jira_stories, rice_table


def test_rice_scores_exact():
    scores = sorted(rice_table().score.astype(int).tolist(), reverse=True)
    assert scores == [160_000, 80_000, 75_000, 52_500, 24_000, 10_000]


def test_rice_top_item_matches_v2():
    t = rice_table().sort_values("score", ascending=False)
    assert t.item.iloc[0] == "AI explanation plus one-tap safe retry"


def test_telemetry_not_scored():
    # v2 §13.3: the telemetry contract is a prerequisite and is not scored.
    assert not rice_table()["item"].str.contains("telemetry", case=False).any()


def test_every_story_links_to_an_epic():
    stories = jira_stories()
    assert stories["Epic Name"].isin(EPICS).all()
    assert stories["Epic Link"].isin(EPICS).all()
