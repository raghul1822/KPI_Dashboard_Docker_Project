# KPI & Sales Dashboard

An interactive sales analytics dashboard built with **Streamlit** and packaged with **Docker**. Upload a CSV or Excel file of sales records, or use the bundled sample data, then explore KPIs, revenue trends and regional performance with live filters.

The app is designed to run the same way everywhere: as a container, locally, or in CI.

---

## Highlights

- **Containerised** with a slim Python image, a locked dependency set (`uv.lock`), a non-root user and a built-in health check
- **Interactive Streamlit UI** with region and date-range filters that update every metric and chart
- **KPI cards** for revenue, orders, units sold and average order value, each compared against the previous period of equal length
- **Adaptive trend chart** that switches between daily, weekly and monthly grouping based on the selected date span
- **Data validation** with clear error messages and a count of rows ignored during cleaning
- **Filtered data export** to CSV
- **Tested and linted** with pytest and ruff, with GitHub Actions CI

---

## Tech stack

| Layer          | Tools                                   |
|----------------|-----------------------------------------|
| UI             | Streamlit                               |
| Data           | pandas, openpyxl (Excel support)        |
| Visualisation  | Plotly Express                          |
| Packaging      | uv, `pyproject.toml`, `uv.lock`         |
| Container      | Docker (`python:3.12-slim`)             |
| Quality        | pytest, ruff, GitHub Actions            |

---

## Quick start with Docker

**Prerequisites:** [Docker](https://docs.docker.com/get-docker/) installed and running.

```bash
git clone https://github.com/<your-username>/kpi-dashboard.git
cd kpi-dashboard

docker build -t kpi-dashboard .
docker run --rm -p 8501:8501 kpi-dashboard
```

Open **http://localhost:8501** in your browser.

### Common Docker options

| Goal                          | Command                                                                       |
|-------------------------------|-------------------------------------------------------------------------------|
| Run in the background         | `docker run -d --name kpi -p 8501:8501 kpi-dashboard`                         |
| Use a different host port     | `docker run --rm -p 8080:8501 kpi-dashboard` then open http://localhost:8080 |
| Allow larger uploads (MB)     | `docker run --rm -p 8501:8501 -e STREAMLIT_SERVER_MAX_UPLOAD_SIZE=500 kpi-dashboard` |
| Check container health        | `docker ps` (look for `healthy` in the STATUS column)                         |
| View logs                     | `docker logs -f kpi`                                                          |
| Stop the background container | `docker stop kpi`                                                             |

### About the image

- **Base image:** `python:3.12-slim` for a small footprint
- **Reproducible dependencies:** installed from `uv.lock` with `uv sync --frozen`, using the same uv version the lock file was created with
- **Layer caching:** dependencies are installed in their own layer, so editing application code does not reinstall packages
- **Security:** runs as an unprivileged user (`appuser`, UID 1000), not root
- **Health check:** polls Streamlit's `/_stcore/health` endpoint every 30 seconds
- **Build exclusions:** `.dockerignore` keeps tests, Git metadata, virtual environments and secrets out of the image

Changing the code requires rebuilding the image:

```bash
docker build -t kpi-dashboard .
```

---

## Local development (without Docker)

**Prerequisites:** Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                          # create the virtual environment from uv.lock
uv run streamlit run app.py      # start the app at http://localhost:8501
```

---

## Using your own data

Upload a file through the sidebar. Supported formats are `.csv`, `.xlsx` and `.xls`.

The file must contain these columns. Column names are case-insensitive, and spaces are converted to underscores (so `Unit Price` is read as `unit_price`).

| Column       | Type   | Example      | Notes                              |
|--------------|--------|--------------|------------------------------------|
| `date`       | date   | `2026-03-14` | Unparseable dates are ignored      |
| `region`     | text   | `North`      | Leading and trailing spaces trimmed |
| `product`    | text   | `Laptop`     |                                    |
| `units`      | number | `3`          | Rows with units ≤ 0 are ignored    |
| `unit_price` | number | `899.00`     | Negative prices are ignored        |

`revenue` is calculated as `units × unit_price`. Each row is treated as one order. If any rows are ignored, the dashboard shows how many.

To regenerate the synthetic sample dataset with different settings:

```bash
uv run python scripts/generate_sample_data.py --rows 5000 --seed 7
```

---

## Configuration

| Setting          | Where        | Default | Notes                                       |
|------------------|--------------|---------|---------------------------------------------|
| Currency symbol  | `app.py`     | `$`     | Change `CURRENCY` to `₹` for rupees         |
| Upload size      | Environment  | 200 MB  | `STREAMLIT_SERVER_MAX_UPLOAD_SIZE` (in MB)  |
| Host port        | `docker run` | `8501`  | Map any free host port to container `8501`  |

---

## Project structure

```
kpi-dashboard/
├── app.py                       # Streamlit UI: layout, filters, wiring
├── kpi_dashboard/
│   ├── data.py                  # Load, validate and clean input files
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
├── Dockerfile                   # Container image definition
├── .dockerignore                # Files excluded from the image
├── pyproject.toml               # Project metadata and tool settings
├── uv.lock                      # Pinned dependency versions
└── README.md
```

The `kpi_dashboard/` package has no Streamlit imports. The data and metric logic can be tested and reused independently of the UI.

---

## Testing and linting

```bash
uv run pytest        # 14 unit tests for data cleaning, filtering and KPIs
uv run ruff check .  # lint
```

With Docker, run the tests on the host (they are excluded from the image by design). GitHub Actions runs both commands on every push and pull request.

---

## Troubleshooting

| Problem                                   | Fix                                                                                   |
|-------------------------------------------|---------------------------------------------------------------------------------------|
| `port is already allocated`               | Another process uses 8501. Use a different host port, e.g. `-p 8080:8501`.           |
| Upload fails for a large file             | Increase `STREAMLIT_SERVER_MAX_UPLOAD_SIZE`.                                          |
| "Missing required column(s)" error        | Check the file against the table in [Using your own data](#using-your-own-data).      |
| Container shows `unhealthy`               | Run `docker logs <container>` to see the Streamlit error.                             |
| Code changes do not appear in the container | Rebuild the image with `docker build -t kpi-dashboard .`.                           |