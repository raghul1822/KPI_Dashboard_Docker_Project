"""Interactive KPI and sales dashboard built with Streamlit.

Run with:  uv run streamlit run app.py
"""

from __future__ import annotations

import io
from pathlib import Path

import streamlit as st

from kpi_dashboard.charts import revenue_by_region_chart, revenue_trend_chart
from kpi_dashboard.data import load_sales
from kpi_dashboard.filters import apply_filters
from kpi_dashboard.metrics import (
    compute_kpis,
    pct_change,
    previous_period,
    revenue_by_period,
    revenue_by_region,
)

SAMPLE_FILE = Path(__file__).parent / "data" / "sample_sales.csv"
CURRENCY = "$"  # change to "₹" for rupees

st.set_page_config(page_title="KPI & Sales Dashboard", page_icon="📈", layout="wide")


@st.cache_data(show_spinner="Loading data...")
def get_data(content: bytes, filename: str):
    """Cached loader. Keyed on the file bytes, so a new upload triggers a fresh load."""
    return load_sales(io.BytesIO(content), filename)


def fmt_money(value: float) -> str:
    return f"{CURRENCY}{value:,.0f}"


def fmt_delta(pct: float | None) -> str | None:
    return None if pct is None else f"{pct:+.1f}%"


def main() -> None:
    st.title("KPI & Sales Dashboard")

    with st.sidebar:
        st.header("Data")
        uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
        if uploaded is None:
            st.caption(f"Using sample data: {SAMPLE_FILE.name}")

    if uploaded is not None:
        content, filename = uploaded.getvalue(), uploaded.name
    else:
        content, filename = SAMPLE_FILE.read_bytes(), SAMPLE_FILE.name

    try:
        df, dropped = get_data(content, filename)
    except ValueError as exc:
        st.error(f"Could not load this file: {exc}")
        st.stop()

    if dropped:
        st.warning(f"Ignored {dropped:,} row(s) with missing or invalid values.")

    with st.sidebar:
        st.header("Filters")
        all_regions = sorted(df["region"].unique())
        selected_regions = st.multiselect("Regions", all_regions, default=all_regions)

        min_day = df["date"].min().date()
        max_day = df["date"].max().date()
        date_range = st.date_input(
            "Date range",
            value=(min_day, max_day),
            min_value=min_day,
            max_value=max_day,
        )

    if not selected_regions:
        st.info("Select at least one region in the sidebar.")
        st.stop()

    if not (isinstance(date_range, tuple) and len(date_range) == 2):
        st.info("Select both a start and an end date in the sidebar.")
        st.stop()

    start, end = date_range
    prev_start, prev_end = previous_period(start, end)

    current = apply_filters(df, selected_regions, start, end)
    previous = apply_filters(df, selected_regions, prev_start, prev_end)

    if current.empty:
        st.warning("No sales match these filters.")
        st.stop()

    kpi = compute_kpis(current)
    prev_kpi = compute_kpis(previous)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Revenue",
        fmt_money(kpi.revenue),
        fmt_delta(pct_change(kpi.revenue, prev_kpi.revenue)),
    )
    c2.metric(
        "Orders",
        f"{kpi.orders:,}",
        fmt_delta(pct_change(kpi.orders, prev_kpi.orders)),
    )
    c3.metric(
        "Units sold",
        f"{kpi.units:,}",
        fmt_delta(pct_change(kpi.units, prev_kpi.units)),
    )
    c4.metric(
        "Avg order value",
        fmt_money(kpi.avg_order_value),
        fmt_delta(pct_change(kpi.avg_order_value, prev_kpi.avg_order_value)),
    )
    st.caption(
        f"Deltas compare with the previous period: {prev_start:%d %b %Y} to {prev_end:%d %b %Y}."
    )

    left, right = st.columns([3, 2])
    with left:
        st.plotly_chart(revenue_trend_chart(revenue_by_period(current)))
    with right:
        st.plotly_chart(revenue_by_region_chart(revenue_by_region(current)))

    with st.expander("View filtered data"):
        st.dataframe(current.sort_values("date"), hide_index=True)
        st.download_button(
            "Download filtered CSV",
            data=current.to_csv(index=False).encode("utf-8"),
            file_name="filtered_sales.csv",
            mime="text/csv",
        )


main()
