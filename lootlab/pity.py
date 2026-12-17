"""Pity-timer analysis added after the initial release."""
from __future__ import annotations

from typing import Dict, List

from .core import LootEntry, probability


def pity_expected_rolls(entries: List[LootEntry], target: str, pity_after: int) -> float:
    """Expected rolls to obtain `target` with a hard pity cap.

    Each roll independently hits `target` with probability p; if it has not appeared
    after `pity_after` consecutive misses, the next roll is guaranteed.
    """
    p = probability(entries)[target]
    if p <= 0:
        return float("inf")
    if pity_after < 1:
        raise ValueError("pity_after must be >= 1")
    q = 1.0 - p
    # E = (1 - q^N) / p, capped by the pity guarantee.
    return min((1 - q ** pity_after) / p, float(pity_after))


def pity_rate(entries: List[LootEntry], target: str, pity_after: int) -> Dict[str, float]:
    """Report baseline rate, guaranteed ceiling and average rolls to target."""
    if pity_after < 1:
        raise ValueError("pity_after must be >= 1")
    p = probability(entries)[target]
    return {
        "base_rate": round(p, 6),
        "max_rolls_to_target": pity_after + 1,
        "expected_rolls": round(pity_expected_rolls(entries, target, pity_after), 4),
    }
