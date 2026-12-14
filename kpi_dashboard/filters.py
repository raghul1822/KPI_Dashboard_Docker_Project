"""Filtering helpers used by the sidebar controls."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date

import pandas as pd


def apply_filters(
    df: pd.DataFrame,
    regions: Sequence[str],
    start: date,
    end: date,
) -> pd.DataFrame:
    """Return rows whose date falls in [start, end] (inclusive) and whose region is selected.

    An empty ``regions`` sequence matches no rows.
    """
    mask = df["date"].between(pd.Timestamp(start), pd.Timestamp(end))
    mask &= df["region"].isin(list(regions))
    return df.loc[mask]
