import pytest

from ani_presyo import (
    CommoditySeries, PerishableCrop, RegionalMarketBasket, StapleGrain,
    calculate_markup_pct, format_php, summarize_commodity,
)


def sample_commodity():
    return CommoditySeries("Corn", "Region X", [10, 20, 30], [15, 25, 40])


def test_clean_prices_removes_zero_entries():
    item = CommoditySeries("Corn", "Region X", [10, 0, 30], [15, 25, 40])
    item.clean_prices()
    assert item.farmgate_prices == [10.0, 30.0]
    assert item.retail_prices == [15.0, 40.0]


def test_negative_prices_are_rejected():
    with pytest.raises(ValueError):
        CommoditySeries("Corn", "Region X", [-1], [2])


def test_price_spreads():
    assert sample_commodity().compute_spreads() == [5.0, 5.0, 10.0]


def test_spike_detection():
    item = CommoditySeries("Onion", "Region X", [10, 10, 10], [100, 110, 150])
    assert item.detect_spikes(0.25) == [2]


def test_staple_grain_overrides_spike_detection_with_ceiling():
    rice = StapleGrain("Rice", "Region X", [20, 20], [30, 55], reference_ceiling=50)
    assert rice.detect_spikes(0.50) == [1]


def test_perishable_crop_adjusts_spread():
    onion = PerishableCrop("Onion", "Region X", [100], [130], spoilage_factor=0.20)
    assert onion.compute_spreads() == [5.0]


def test_basket_composition_and_length():
    basket = RegionalMarketBasket("Region X", [sample_commodity()])
    assert len(basket) == 1
    basket.add_commodity(CommoditySeries("Rice", "Region X", [20], [30]))
    assert len(basket) == 2


def test_basket_rejects_wrong_item_type():
    basket = RegionalMarketBasket("Region X")
    with pytest.raises(TypeError):
        basket.add_commodity("not a commodity")


def test_basket_addition_merges_commodities():
    a = RegionalMarketBasket("Region X", [sample_commodity()])
    b = RegionalMarketBasket("Region X", [CommoditySeries("Rice", "Region X", [20], [30])])
    merged = a + b
    assert len(merged) == 2


def test_utility_helpers():
    assert calculate_markup_pct(10, 15) == 50.0
    assert calculate_markup_pct(0, 15) == 0.0
    assert format_php(1234.5) == "PHP 1,234.50"
    assert summarize_commodity(sample_commodity())["records"] == 3


def test_dunder_comparison_and_repr():
    low = CommoditySeries("A", "Region X", [10], [20])
    high = CommoditySeries("B", "Region X", [10], [30])
    assert low < high
    assert "CommoditySeries" in repr(low)
    assert len(low) == 1
