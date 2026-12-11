"""Power / sample-size calculation (ADR 0008).

Responsibility: two-proportion sample size for the A/B test. Inputs: baseline rate,
minimum detectable effect, alpha, power. Outputs: required users per arm.
"""
from __future__ import annotations

import math

from scipy import stats


def sample_size_two_proportions(p1: float, p2: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Users per arm to detect p2 - p1 with the given alpha and power (two-sided)."""
    if p2 <= p1:
        raise ValueError("p2 (expected) must be greater than p1 (baseline)")
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)
    pbar = (p1 + p2) / 2
    numerator = (
        z_alpha * math.sqrt(2 * pbar * (1 - pbar))
        + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    ) ** 2
    return math.ceil(numerator / (p2 - p1) ** 2)
