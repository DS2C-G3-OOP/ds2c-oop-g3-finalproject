"""Composition container grouping multiple commodity series for a region."""

from __future__ import annotations

from ani_presyo.commodities import CommoditySeries


class RegionalMarketBasket:
    """Aggregates multiple CommoditySeries objects within a region."""

    def __init__(
        self,
        region: str,
        commodities: list[CommoditySeries] | None = None,
    ) -> None:
        self._region = region.strip()
        self._commodities: list[CommoditySeries] = []
        for item in commodities or []:
            self.add_commodity(item)

    @property
    def region(self) -> str:
        """Return the basket region name."""
        return self._region

    def add_commodity(self, item: CommoditySeries) -> None:
        """Add a CommoditySeries instance to the basket."""
        if not isinstance(item, CommoditySeries):
            raise TypeError("Expected a CommoditySeries instance.")
        self._commodities.append(item)

    def average_markup_pct(self) -> float:
        """Compute mean percentage markup across all commodities with valid data."""
        ratios: list[float] = []
        for item in self._commodities:
            for fg, rt in zip(item.farmgate_prices, item.retail_prices):
                if fg > 0:
                    ratios.append(((rt - fg) / fg) * 100.0)
        if not ratios:
            return 0.0
        return round(sum(ratios) / len(ratios), 2)

    def flagged_commodities(self, threshold: float = 0.25) -> list[str]:
        """Return names of commodities that have at least one detected price spike."""
        return [
            item.name
            for item in self._commodities
            if item.detect_spikes(threshold=threshold)
        ]

    def __add__(self, other: object) -> RegionalMarketBasket:
        if not isinstance(other, RegionalMarketBasket):
            return NotImplemented
        merged_name = (
            self._region
            if self._region.lower() == other._region.lower()
            else f"{self._region} + {other._region}"
        )
        return RegionalMarketBasket(
            region=merged_name,
            commodities=[*self._commodities, *other._commodities],
        )

    def __len__(self) -> int:
        return len(self._commodities)

    def __repr__(self) -> str:
        return (
            f"RegionalMarketBasket(region={self._region!r}, "
            f"commodities={len(self)})"
        )
