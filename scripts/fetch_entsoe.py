"""Download Swiss and German day-ahead prices and solar generation from ENTSO-E.

Run once on your own computer (the ENTSO-E API needs a personal token):

    pip install -r scripts/requirements-data.txt
    $env:ENTSOE_API_KEY = "your-token-here"      # PowerShell
    python scripts/fetch_entsoe.py

It writes data/prices_solar.csv (hourly, Europe/Zurich time), which the
solar cannibalisation post reads. Commit that file so the site can build.
"""

import os
import sys
import time
from pathlib import Path

import pandas as pd
from entsoe import EntsoePandasClient

START_YEAR = 2019
END_YEAR = 2025  # inclusive
TZ = "Europe/Zurich"
OUT = Path(__file__).resolve().parents[1] / "data" / "prices_solar.csv"

SERIES = {
    # column name: (area code, kind)
    "price_ch": ("CH", "price"),
    "price_de": ("DE_LU", "price"),
    "solar_ch": ("CH", "solar"),
    "solar_de": ("DE_LU", "solar"),
}


def fetch_year(client, area, kind, year):
    start = pd.Timestamp(f"{year}-01-01", tz=TZ)
    end = pd.Timestamp(f"{year + 1}-01-01", tz=TZ)
    for attempt in range(3):
        try:
            if kind == "price":
                s = client.query_day_ahead_prices(area, start=start, end=end)
            else:
                g = client.query_generation(area, start=start, end=end, psr_type="B16")
                # entsoe-py returns a DataFrame; keep actual aggregated output
                if isinstance(g, pd.DataFrame):
                    cols = [c for c in g.columns if "Consumption" not in str(c)]
                    s = g[cols].sum(axis=1, min_count=1)
                else:
                    s = g
            return s
        except Exception as exc:  # network hiccups, empty years
            print(f"  {area} {kind} {year}: attempt {attempt + 1} failed ({exc})")
            time.sleep(5)
    return pd.Series(dtype=float)


def main():
    token = os.environ.get("ENTSOE_API_KEY")
    if not token:
        sys.exit("Set the ENTSOE_API_KEY environment variable first.")
    client = EntsoePandasClient(api_key=token)

    columns = {}
    for name, (area, kind) in SERIES.items():
        parts = []
        for year in range(START_YEAR, END_YEAR + 1):
            print(f"Fetching {name} {year} ...")
            parts.append(fetch_year(client, area, kind, year))
        s = pd.concat(parts)
        s = s[~s.index.duplicated()].sort_index()
        # Day-ahead moved to 15-minute products in 2025: average to hourly
        columns[name] = s.tz_convert(TZ).resample("1h").mean()

    df = pd.DataFrame(columns)
    df.index.name = "timestamp"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, float_format="%.3f")

    print(f"\nWrote {len(df):,} rows to {OUT}")
    print("Share of missing values per column:")
    print(df.isna().mean().round(3).to_string())


if __name__ == "__main__":
    main()
