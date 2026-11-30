"""Utility helpers for farmgate-to-retail price analysis in ani-presyo."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ani_presyo.commodities import CommoditySeries


def calculate_markup_pct(farmgate_price: float, retail_price: float) -> float:
    """Return percentage markup from farmgate to retail, or 0.0 when farmgate <= 0."""
    if farmgate_price <= 0:
        return 0.0
    return round(((retail_price - farmgate_price) / farmgate_price) * 100.0, 2)


def format_php(amount: float) -> str:
    """Format a numeric amount as a Philippine peso string."""
    return f"PHP {amount:,.2f}"


def summarize_commodity(commodity: CommoditySeries) -> dict[str, object]:
    """Return a compact dictionary summary of a commodity's prices and spreads."""
    spreads = commodity.compute_spreads()
    avg_spread = round(sum(spreads) / len(spreads), 2) if spreads else 0.0
    return {
        "name": commodity.name,
        "region": commodity.region,
        "records": len(commodity),
        "avg_retail_price": commodity.average_retail_price(),
        "avg_spread": avg_spread,
        "spike_indices": commodity.detect_spikes(),
    }
