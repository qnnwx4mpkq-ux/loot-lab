import pytest
from lootlab.core import (LootEntry, probability, expected_value, simulate,
                          render_report, total_weight)


def entries():
    return [LootEntry("common", 80), LootEntry("rare", 19), LootEntry("legend", 1)]


def test_total_weight_and_probability():
    assert total_weight(entries()) == 100
    p = probability(entries())
    assert p == pytest.approx({"common": 0.8, "rare": 0.19, "legend": 0.01})
    assert sum(p.values()) == pytest.approx(1.0)


def test_expected_value():
    ev = expected_value(entries(), {"common": 1, "rare": 10, "legend": 100})
    assert ev == pytest.approx(0.8 + 1.9 + 1.0)


def test_expected_value_missing():
    with pytest.raises(ValueError):
        expected_value(entries(), {"common": 1})


def test_simulate_is_seeded_and_close():
    a = simulate(entries(), 5000, seed=1)
    b = simulate(entries(), 5000, seed=1)
    assert a == b
    assert sum(a.values()) == 5000
    assert a["common"] / 5000 == pytest.approx(0.8, abs=0.03)


def test_validation():
    with pytest.raises(ValueError):
        LootEntry("bad", -1)
    with pytest.raises(ValueError):
        total_weight([])
    with pytest.raises(ValueError):
        total_weight([LootEntry("zero", 0)])
    with pytest.raises(ValueError):
        simulate(entries(), 0)


def test_render_report():
    txt = render_report(entries())
    assert "legend" in txt and "Expected" not in txt
