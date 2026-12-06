"""Core commodity classes for farmgate and retail price analysis."""

from __future__ import annotations


class CommoditySeries:
    """Represents a time-ordered price series for an agricultural commodity."""

    def __init__(
        self,
        name: str,
        region: str,
        farmgate_prices: list[float],
        retail_prices: list[float],
    ) -> None:
        if len(farmgate_prices) != len(retail_prices):
            raise ValueError("farmgate_prices and retail_prices must have equal length.")
        self._name = name.strip()
        self._region = region.strip()
        self._farmgate_prices: list[float] = []
        self._retail_prices: list[float] = []
        self.farmgate_prices = farmgate_prices
        self.retail_prices = retail_prices

    @property
    def name(self) -> str:
        return self._name

    @property
    def region(self) -> str:
        return self._region

    @property
    def farmgate_prices(self) -> list[float]:
        return list(self._farmgate_prices)

    @farmgate_prices.setter
    def farmgate_prices(self, values: list[float]) -> None:
        if any(v < 0 for v in values):
            raise ValueError("Prices cannot be negative.")
        self._farmgate_prices = [float(v) for v in values]

    @property
    def retail_prices(self) -> list[float]:
        return list(self._retail_prices)

    @retail_prices.setter
    def retail_prices(self, values: list[float]) -> None:
        if any(v < 0 for v in values):
            raise ValueError("Prices cannot be negative.")
        self._retail_prices = [float(v) for v in values]

    def clean_prices(self) -> None:
        cleaned_fg: list[float] = []
        cleaned_rt: list[float] = []
        for fg, rt in zip(self._farmgate_prices, self._retail_prices):
            if fg > 0 and rt > 0:
                cleaned_fg.append(fg)
                cleaned_rt.append(rt)
        self._farmgate_prices = cleaned_fg
        self._retail_prices = cleaned_rt

    def compute_spreads(self) -> list[float]:
        return [round(rt - fg, 2) for fg, rt in zip(self._farmgate_prices, self._retail_prices)]

    def detect_spikes(self, threshold: float = 0.25) -> list[int]:
        spikes: list[int] = []
        for i in range(1, len(self._retail_prices)):
            prev = self._retail_prices[i - 1]
            curr = self._retail_prices[i]
            if prev > 0 and ((curr - prev) / prev) >= threshold:
                spikes.append(i)
        return spikes

    def average_retail_price(self) -> float:
        if not self._retail_prices:
            return 0.0
        return round(sum(self._retail_prices) / len(self._retail_prices), 2)

    def __len__(self) -> int:
        return len(self._retail_prices)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CommoditySeries):
            return NotImplemented
        return (
            self._name.lower() == other._name.lower()
            and self._region.lower() == other._region.lower()
        )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, CommoditySeries):
            return NotImplemented
        return self.average_retail_price() < other.average_retail_price()

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(name={self._name!r}, region={self._region!r}, "
            f"records={len(self)})"
        )


class StapleGrain(CommoditySeries):
    """Subclass for staple grains with a policy or reference price ceiling."""

    def __init__(
        self,
        name: str,
        region: str,
        farmgate_prices: list[float],
        retail_prices: list[float],
        reference_ceiling: float,
    ) -> None:
        super().__init__(name, region, farmgate_prices, retail_prices)
        if reference_ceiling <= 0:
            raise ValueError("reference_ceiling must be positive.")
        self._reference_ceiling = float(reference_ceiling)

    @property
    def reference_ceiling(self) -> float:
        return self._reference_ceiling

    def detect_spikes(self, threshold: float = 0.25) -> list[int]:
        flagged = set(super().detect_spikes(threshold=threshold))
        for idx, price in enumerate(self._retail_prices):
            if price > self._reference_ceiling:
                flagged.add(idx)
        return sorted(flagged)


class PerishableCrop(CommoditySeries):
    """Subclass for perishable crops accounting for post-harvest spoilage."""

    def __init__(
        self,
        name: str,
        region: str,
        farmgate_prices: list[float],
        retail_prices: list[float],
        spoilage_factor: float = 0.15,
    ) -> None:
        super().__init__(name, region, farmgate_prices, retail_prices)
        if not 0.0 <= spoilage_factor < 1.0:
            raise ValueError("spoilage_factor must be between 0.0 and 1.0.")
        self._spoilage_factor = float(spoilage_factor)

    @property
    def spoilage_factor(self) -> float:
        return self._spoilage_factor

    def compute_spreads(self) -> list[float]:
        spreads: list[float] = []
        for fg, rt in zip(self._farmgate_prices, self._retail_prices):
            adjusted_fg = fg / (1.0 - self._spoilage_factor)
            spreads.append(round(rt - adjusted_fg, 2))
        return spreads
