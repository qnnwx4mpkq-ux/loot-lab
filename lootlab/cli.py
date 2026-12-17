"""Command-line interface for LootLab."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from .core import LootEntry, probability, expected_value, simulate, render_report

__version__ = "0.2.0"


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lootlab",
        description="Compute exact loot-table probabilities and expected value.",
    )
    parser.add_argument("--version", action="version", version=f"lootlab {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("analyze", help="analyze a loot table")
    p.add_argument("table", help='JSON list of {"item","weight"}')
    p.add_argument("--values", help='JSON map of item->value for EV calculation')
    p.add_argument("-f", "--format", choices=["text", "json"], default="text")

    s = sub.add_parser("simulate", help="Monte Carlo verification")
    s.add_argument("table")
    s.add_argument("--rolls", type=int, default=10000)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--tolerance", type=float, default=0.02,
                   help="exit 1 if simulated rate differs from exact by more than this")

    py = sub.add_parser("pity", help="hard-pity analysis for a target item (v0.2)")
    py.add_argument("table")
    py.add_argument("--target", required=True)
    py.add_argument("--pity-after", type=int, required=True)
    return parser


def main(argv: Optional[list] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        entries = [LootEntry(d["item"], float(d["weight"])) for d in _load(args.table)]
        if args.command == "analyze":
            values = _load(args.values) if args.values else None
            if args.format == "json":
                out = {"probabilities": probability(entries)}
                if values:
                    out["expected_value"] = expected_value(entries, values)
                print(json.dumps(out, indent=2))
            else:
                print(render_report(entries, values))
            return 0
        if args.command == "pity":
            from .pity import pity_rate
            metrics = pity_rate(entries, args.target, args.pity_after)
            print(json.dumps(metrics, indent=2))
            return 0
        if args.command == "simulate":
            counts = simulate(entries, args.rolls, args.seed)
            probs = probability(entries)
            print(f"Simulated {args.rolls} rolls (seed={args.seed}):")
            worst = 0.0
            for item, c in counts.items():
                rate = c / args.rolls
                delta = abs(rate - probs[item])
                worst = max(worst, delta)
                print(f"  {item:<16} {rate:>7.2%} (exact {probs[item]:.2%}, delta {delta:.3%})")
            if worst > args.tolerance:
                return 1
            return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
