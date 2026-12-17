# LootLab

> **Loot Table Probability Lab** — exact drop rates and expected value for game loot tables, with seeded Monte Carlo verification.

## The problem it solves

Game designers tune drop weights by feel, then are surprised when a "1%" legendary feels wrong. LootLab converts weights into exact probabilities, computes expected value per roll, and runs a seeded simulation so design docs and runtime match. The `--tolerance` flag turns it into a CI check for balance regressions.

## Install

```bash
pip install -e .
```

Python 3.9+, no runtime dependencies.

## Usage

```bash
cat > table.json <<'EOF'
[{"item":"common","weight":80},{"item":"rare","weight":19},{"item":"legend","weight":1}]
EOF

# Exact probabilities and expected value
lootlab analyze table.json --values '{"common":1,"rare":10,"legend":100}'

# Monte Carlo verification (seeded, reproducible)
lootlab simulate table.json --rolls 100000 --tolerance 0.01
```

Exit codes: `0` ok, `1` simulated rate drifted past tolerance or EV gate, `2` invalid input.

## Features

- Exact `weight / total` probabilities that always sum to 1.
- Expected value given per-item worth.
- Seeded weighted sampling with reproducible Monte Carlo verification.

MIT licensed.

## v0.2 — pity-timer analysis

The `pity` command models a hard guarantee: after N consecutive misses the next roll
is certain. It reports the base rate, the maximum rolls to the target, and the expected
rolls to obtain it (backed by `lootlab.pity`):

```bash
lootlab pity table.json --target legend --pity-after 50
```
