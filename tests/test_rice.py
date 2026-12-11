"""RICE scores reproduce the Brief §13.3 figures exactly, and every story links to an epic."""
from __future__ import annotations

from src.export.roadmap import EPICS, jira_stories, rice_table


def test_rice_scores_exact():
    scores = sorted(rice_table().score.astype(int).tolist(), reverse=True)
    assert scores == [160_000, 80_000, 75_000, 52_500, 24_000, 10_000]


def test_rice_sorted_descending():
    t = rice_table().sort_values("score", ascending=False)
    assert t.epic.iloc[0] == "Telemetry"  # foundation ranks first


def test_every_story_links_to_an_epic():
    stories = jira_stories()
    assert stories["Epic Name"].isin(EPICS).all()
    assert stories["Epic Link"].isin(EPICS).all()
    assert set(stories["Epic Name"]).issubset(set(EPICS))
