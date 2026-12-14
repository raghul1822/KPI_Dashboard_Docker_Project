# KPI & Sales Dashboard

An interactive Streamlit dashboard that reads a CSV or Excel file of sales records and shows headline KPIs, a revenue trend and a revenue-by-region breakdown. Filters for region and date range update every metric and chart.

## Features

- Upload your own CSV or Excel file, or use the bundled sample data
- Sidebar filters: multi-select regions and a date range
- KPI cards (revenue, orders, units sold, average order value) with change versus the previous period of equal length
- Revenue trend chart that switches between daily, weekly and monthly grouping based on the date span
- Revenue by region bar chart
- Data validation with clear error messages and a count of ignored rows
- Download the filtered data as CSV

## Project structure

```
kpi-dashboard/
├── app.py                       # Streamlit UI: layout, filters, wiring
├── kpi_dashboard/
│   ├── data.py                  # Load, validate and clean the input file
│   ├── filters.py               # Date and region filtering
│   ├── metrics.py               # KPIs, period comparison, aggregations
│   └── charts.py                # Plotly chart builders
├── data/
│   └── sample_sales.csv         # Synthetic sample dataset
├── scripts/
│   └── generate_sample_data.py  # Regenerates the sample CSV
├── tests/
│   ├── test_data.py
│   └── test_metrics.py
├── .github/workflows/ci.yml     # Lint and test on every push
├── Dockerfile                   # Container image for the app
├── .dockerignore
├── pyproject.toml
├── uv.lock                      # Pinned dependency versions
└── README.md
```

## Data format

The file needs these columns (names are case-insensitive, and spaces become underscores):

| Column       | Type   | Example      |
|--------------|--------|--------------|
| `date`       | date   | `2026-03-14` |
| `region`     | text   | `North`      |
| `product`    | text   | `Laptop`     |
| `units`      | number | `3`          |
| `unit_price` | number | `899.00`     |

`revenue` is calculated as `units × unit_price`. Each row is treated as one order.

## Setup

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

## Run

```bash
uv run streamlit run app.py
```

The app opens at http://localhost:8501.

To regenerate the sample data:

```bash
uv run python scripts/generate_sample_data.py --rows 5000 --seed 7
```

## Run with Docker

Requires Docker.

```bash
docker build -t kpi-dashboard .
docker run --rm -p 8501:8501 kpi-dashboard
```

Then open http://localhost:8501. The image uses a slim Python base, installs dependencies from `uv.lock` so builds are reproducible, runs as a non-root user, and includes a health check against Streamlit's `/_stcore/health` endpoint.

To use your own file without rebuilding the image, upload it through the sidebar. Changing the code means rebuilding.

## Test and lint

```bash
uv run pytest
uv run ruff check .
```

## Notes

- Change the currency symbol in `app.py` (`CURRENCY`).
- The data loading and metric code lives in `kpi_dashboard/` with no Streamlit imports, so it can be tested directly and reused in other projects.