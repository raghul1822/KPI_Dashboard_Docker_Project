"""Loading, validating and cleaning sales data."""

from __future__ import annotations

from typing import IO

import pandas as pd

REQUIRED_COLUMNS = ["date", "region", "product", "units", "unit_price"]


class DataValidationError(ValueError):
    """The file is missing required columns or has no usable rows."""


def load_sales(source: IO[bytes] | str, filename: str) -> tuple[pd.DataFrame, int]:
    """Read a CSV or Excel file and return (clean_frame, number_of_rows_dropped)."""
    if filename.lower().endswith((".xlsx", ".xls")):
        raw = pd.read_excel(source)
    else:
        raw = pd.read_csv(source)
    return clean_sales(raw)


def clean_sales(raw: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Normalise column names and types, add a revenue column and drop unusable rows."""
    df = raw.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"Missing required column(s): {', '.join(missing)}")

    total_rows = len(df)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["units"] = pd.to_numeric(df["units"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["region"] = df["region"].astype("string").str.strip()
    df["product"] = df["product"].astype("string").str.strip()

    df = df.dropna(subset=REQUIRED_COLUMNS)
    df = df[(df["units"] > 0) & (df["unit_price"] >= 0)]
    df = df.assign(revenue=df["units"] * df["unit_price"]).reset_index(drop=True)

    if df.empty:
        raise DataValidationError("No valid rows found after cleaning.")

    return df, total_rows - len(df)
