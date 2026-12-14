"""Plotly chart builders for the dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure


def revenue_trend_chart(trend: pd.DataFrame) -> Figure:
    fig = px.line(
        trend,
        x="period",
        y="revenue",
        markers=True,
        title="Revenue over time",
        labels={"period": "", "revenue": "Revenue"},
        template="plotly_white",
    )
    fig.update_layout(height=380, margin={"l": 10, "r": 10, "t": 50, "b": 10})
    return fig


def revenue_by_region_chart(by_region: pd.DataFrame) -> Figure:
    fig = px.bar(
        by_region,
        x="region",
        y="revenue",
        title="Revenue by region",
        labels={"region": "", "revenue": "Revenue"},
        template="plotly_white",
        text_auto=".2s",
    )
    fig.update_layout(height=380, margin={"l": 10, "r": 10, "t": 50, "b": 10})
    return fig
