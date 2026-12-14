import io

import pandas as pd
import pytest

from kpi_dashboard.data import DataValidationError, clean_sales, load_sales


def sample_raw() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Date": ["2026-01-01", "2026-01-02", "not a date"],
            "Region": [" North ", "South", "East"],
            "Product": ["Laptop", "Mouse", "Mouse"],
            "Units": [2, 3, 1],
            "Unit Price": [100.0, 20.0, 5.0],
        }
    )


def test_clean_normalises_columns_and_computes_revenue():
    df, dropped = clean_sales(sample_raw())

    assert dropped == 1
    assert len(df) == 2
    assert df.loc[0, "region"] == "North"
    assert df.loc[0, "revenue"] == 200.0


def test_missing_required_column_raises():
    raw = sample_raw().drop(columns=["Units"])

    with pytest.raises(DataValidationError, match="units"):
        clean_sales(raw)


def test_non_positive_units_are_dropped():
    raw = sample_raw()
    raw.loc[1, "Units"] = 0

    df, dropped = clean_sales(raw)

    assert dropped == 2  # the zero-unit row and the bad-date row
    assert len(df) == 1


def test_all_rows_invalid_raises():
    raw = sample_raw().iloc[[2]]  # only the bad-date row

    with pytest.raises(DataValidationError):
        clean_sales(raw)


def test_load_sales_reads_csv_bytes():
    csv = b"date,region,product,units,unit_price\n2026-01-01,North,Laptop,2,100\n"

    df, dropped = load_sales(io.BytesIO(csv), "sales.csv")

    assert dropped == 0
    assert df["revenue"].iloc[0] == 200.0
