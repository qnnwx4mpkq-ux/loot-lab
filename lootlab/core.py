"""Exact probability and expected-value calculator for game loot tables."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

__all__ = ["LootEntry", "expected_value", "probability", "simulate", "render_report"]


@dataclass(frozen=True)
class LootEntry:
    item: str
    weight: float

    def __post_init__(self):
        if self.weight < 0:
            raise ValueError(f"{self.item}: weight must be >= 0")


def total_weight(entries: List[LootEntry]) -> float:
    if not entries:
        raise ValueError("loot table must not be empty")
    t = sum(e.weight for e in entries)
    if t <= 0:
        raise ValueError("total weight must be > 0")
    return t


def probability(entries: List[LootEntry]) -> Dict[str, float]:
    """Exact drop probability of each item (weight / total weight)."""
    t = total_weight(entries)
    return {e.item: e.weight / t for e in entries}


def expected_value(entries: List[LootEntry], values: Dict[str, float]) -> float:
    """Expected value per roll given per-item values."""
    probs = probability(entries)
    missing = [e.item for e in entries if e.item not in values]
    if missing:
        raise ValueError(f"missing values for: {missing}")
    return sum(p * values[item] for item, p in probs.items())


def simulate(entries: List[LootEntry], rolls: int, seed: int = 0) -> Dict[str, int]:
    """Monte Carlo draw counts using a seeded weighted random choice."""
    import random
    if rolls < 1:
        raise ValueError("rolls must be >= 1")
    rng = random.Random(seed)
    items = [e.item for e in entries]
    weights = [e.weight for e in entries]
    counts = {item: 0 for item in items}
    for _ in range(rolls):
        pick = rng.choices(items, weights=weights, k=1)[0]
        counts[pick] += 1
    return counts


def render_report(entries: List[LootEntry], values: Dict[str, float] | None = None) -> str:
    probs = probability(entries)
    lines = ["LootLab Probability Report", "=" * 36]
    for e in entries:
        line = f"  {e.item:<16} p={probs[e.item]:>7.2%}  w={e.weight:g}"
        if values:
            line += f"  ev={probs[e.item] * values.get(e.item, 0):.4f}"
        lines.append(line)
    if values:
        lines.append(f"Expected value/roll: {expected_value(entries, values):.4f}")
    return "\n".join(lines)
