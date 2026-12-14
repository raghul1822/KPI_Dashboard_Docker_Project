"""KPI calculations, period comparisons and aggregations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd


@dataclass(frozen=True)
class KPIs:
    revenue: float
    orders: int
    units: int
    avg_order_value: float


def compute_kpis(df: pd.DataFrame) -> KPIs:
    """Summarise a filtered sales frame into headline KPIs."""
    if df.empty:
        return KPIs(revenue=0.0, orders=0, units=0, avg_order_value=0.0)

    revenue = float(df["revenue"].sum())
    orders = len(df)
    return KPIs(
        revenue=revenue,
        orders=orders,
        units=int(df["units"].sum()),
        avg_order_value=revenue / orders,
    )


def previous_period(start: date, end: date) -> tuple[date, date]:
    """Return the window of equal length that ends the day before ``start``."""
    length = (end - start).days + 1
    prev_end = start - timedelta(days=1)
    prev_start = prev_end - timedelta(days=length - 1)
    return prev_start, prev_end


def pct_change(current: float, previous: float) -> float | None:
    """Percentage change from ``previous`` to ``current``, or None when there is no baseline."""
    if previous == 0:
        return None
    return (current - previous) / previous * 100


def revenue_by_period(df: pd.DataFrame) -> pd.DataFrame:
    """Total revenue per day, week or month, chosen by the span of the data."""
    if df.empty:
        return pd.DataFrame(columns=["period", "revenue"])

    span_days = (df["date"].max() - df["date"].min()).days
    if span_days <= 60:
        freq = "D"
    elif span_days <= 365:
        freq = "W-MON"
    else:
        freq = "MS"

    series = df.set_index("date")["revenue"].resample(freq).sum()
    return series.rename_axis("period").reset_index(name="revenue")


def revenue_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Total revenue per region, largest first."""
    if df.empty:
        return pd.DataFrame(columns=["region", "revenue"])

    return (
        df.groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
