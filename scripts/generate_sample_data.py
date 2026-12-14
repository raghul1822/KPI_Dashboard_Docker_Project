"""Generate a synthetic sales dataset for demos and testing.

Usage:
    uv run python scripts/generate_sample_data.py
    uv run python scripts/generate_sample_data.py --rows 5000 --seed 7
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import pandas as pd

REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = {
    "Laptop": 899.0,
    "Monitor": 249.0,
    "Headset": 79.0,
    "Keyboard": 49.0,
    "Mouse": 25.0,
}
DEFAULT_OUT = Path(__file__).resolve().parents[1] / "data" / "sample_sales.csv"


def generate(rows: int, start: str, end: str, seed: int) -> pd.DataFrame:
    rng = random.Random(seed)
    days = pd.date_range(start, end, freq="D")
    n_days = len(days)

    records = []
    for _ in range(rows):
        # Skew toward later dates so the trend chart shows growth over time.
        idx = min(int(n_days * rng.random() ** 0.85), n_days - 1)
        product, base_price = rng.choice(list(PRODUCTS.items()))
        records.append(
            {
                "date": days[idx].date().isoformat(),
                "region": rng.choice(REGIONS),
                "product": product,
                "units": rng.randint(1, 10),
                "unit_price": round(base_price * rng.uniform(0.95, 1.05), 2),
            }
        )

    return pd.DataFrame(records).sort_values("date").reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=3000)
    parser.add_argument("--start", default="2025-01-01")
    parser.add_argument("--end", default="2026-12-12")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    df = generate(args.rows, args.start, args.end, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df):,} rows to {args.out}")


if __name__ == "__main__":
    main()
