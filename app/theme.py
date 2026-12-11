"""Theme — one colour-blind-safe palette for the whole dashboard (Part B).

A single place for every colour so the dashboard is consistent and accessible. The
accent is used for "the one point"; grey for context; red only for an SLO breach.
Palette is the Okabe-Ito colour-blind-safe set.
"""
from __future__ import annotations

# Okabe-Ito colour-blind-safe palette.
BLUE = "#0072B2"
ORANGE = "#E69F00"
GREEN = "#009E73"
RED = "#D55E00"
SKY = "#56B4E9"
PURPLE = "#CC79A7"
GREY = "#999999"
DARK = "#1F3A5F"

ACCENT = BLUE            # "the one point" highlight
CONTEXT = GREY           # everything that is context, not the point
BREACH = RED             # only for an SLO breach

# Streamlit-native colour mapping (used for st.metric delta etc).
STATUS_COLOUR = {"green": GREEN, "amber": ORANGE, "red": RED}
STATUS_ICON = {"green": "✅", "amber": "🟡", "red": "🔴"}
STATUS_TEXT = {"green": "Green", "amber": "Amber", "red": "Red"}
