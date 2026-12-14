from datetime import date

import pandas as pd

from kpi_dashboard.filters import apply_filters
from kpi_dashboard.metrics import (
    compute_kpis,
    pct_change,
    previous_period,
    revenue_by_period,
    revenue_by_region,
)


def make_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-10", "2026-02-01"]),
            "region": ["North", "South", "North", "East"],
            "units": [2, 3, 1, 4],
            "revenue": [200.0, 60.0, 100.0, 400.0],
        }
    )


# --- filters -------------------------------------------------------------


def test_date_filter_is_inclusive():
    df = make_df()
    out = apply_filters(df, ["North", "South", "East"], date(2026, 1, 1), date(2026, 1, 10))
    assert len(out) == 3


def test_region_filter_limits_rows():
    df = make_df()
    out = apply_filters(df, ["North"], date(2026, 1, 1), date(2026, 12, 31))
    assert list(out["region"]) == ["North", "North"]


def test_empty_region_selection_returns_no_rows():
    df = make_df()
    out = apply_filters(df, [], date(2026, 1, 1), date(2026, 12, 31))
    assert out.empty


# --- KPIs ----------------------------------------------------------------


def test_compute_kpis_totals():
    kpi = compute_kpis(make_df())

    assert kpi.revenue == 760.0
    assert kpi.orders == 4
    assert kpi.units == 10
    assert kpi.avg_order_value == 190.0


def test_compute_kpis_empty_frame_is_zero():
    kpi = compute_kpis(make_df().iloc[0:0])

    assert kpi.revenue == 0.0
    assert kpi.orders == 0
    assert kpi.avg_order_value == 0.0


# --- period comparison ---------------------------------------------------


def test_previous_period_has_equal_length_and_ends_the_day_before():
    prev_start, prev_end = previous_period(date(2026, 1, 10), date(2026, 1, 20))

    assert prev_end == date(2026, 1, 9)
    assert prev_start == date(2025, 12, 30)  # 11 days, same as the current window


def test_pct_change_handles_zero_baseline():
    assert pct_change(120, 100) == 20.0
    assert pct_change(5, 0) is None


# --- aggregations --------------------------------------------------------


def test_revenue_by_region_is_sorted_largest_first():
    out = revenue_by_region(make_df())

    assert out.iloc[0]["region"] == "East"  # 400 beats North's 300
    assert out.iloc[0]["revenue"] == 400.0


def test_revenue_by_period_totals_match_source():
    out = revenue_by_period(make_df())

    assert list(out.columns) == ["period", "revenue"]
    assert out["revenue"].sum() == 760.0
