import pytest
from lootlab.core import LootEntry
from lootlab.pity import pity_expected_rolls, pity_rate


def entries():
    return [LootEntry("common", 99), LootEntry("legend", 1)]


def test_pity_expected_rolls_reasonable():
    e = pity_expected_rolls(entries(), "legend", pity_after=50)
    # with p=0.01, uncapped geometric mean is 100; pity cap pulls it below 50
    assert 0 < e <= 50


def test_certain_item_expected_one():
    e = pity_expected_rolls([LootEntry("sure", 1)], "sure", pity_after=10)
    assert e == pytest.approx(1.0)


def test_pity_metrics():
    m = pity_expected_rolls(entries(), "legend", 10)
    assert m > 0
    rate = pity_rate(entries(), "legend", 10)
    assert rate["base_rate"] == pytest.approx(0.01)
    assert rate["max_rolls_to_target"] == 11


def test_validation():
    with pytest.raises(ValueError):
        pity_expected_rolls(entries(), "legend", 0)
