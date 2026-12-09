"""Demonstration of the ani-presyo package."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ani_presyo import (
    CommoditySeries, PerishableCrop, RegionalMarketBasket, StapleGrain,
    calculate_markup_pct, format_php, summarize_commodity,
)


def main() -> None:
    corn = CommoditySeries(
        "Yellow Corn", "Northern Mindanao",
        [18.0, 0.0, 20.0], [30.0, 32.0, 35.0],
    )
    corn.clean_prices()

    rice = StapleGrain(
        "Well-Milled Rice", "Northern Mindanao",
        [22.5, 23.0, 24.5, 25.0], [45.0, 47.0, 52.0, 55.0],
        reference_ceiling=50.0,
    )
    onion = PerishableCrop(
        "Red Onion", "Northern Mindanao",
        [75.0, 80.0, 110.0, 95.0], [120.0, 130.0, 190.0, 160.0],
        spoilage_factor=0.15,
    )
    basket = RegionalMarketBasket("Northern Mindanao", [corn, rice, onion])

    print("ANI-PRESYO DEMO")
    print("Basket:", repr(basket))
    print("Number of commodities:", len(basket))
    print("Average markup:", f"{basket.average_markup_pct()}%")
    print("Flagged commodities:", basket.flagged_commodities(threshold=0.20))
    print("Rice average retail price:", format_php(rice.average_retail_price()))
    print("Rice summary:", summarize_commodity(rice))
    print("Example markup:", f"{calculate_markup_pct(22.5, 45.0)}%")
    print("Rice is cheaper than onion:", rice < onion)


if __name__ == "__main__":
    main()
