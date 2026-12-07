"""Wave data: download from the free Open-Meteo Marine API and keep a local cache.

The cache (data/cache/*.csv) lets the demo run with no internet in the room:
run `python prefetch.py` at home first.
"""
from pathlib import Path

import pandas as pd
import requests

CACHE = Path(__file__).resolve().parent / "data" / "cache"
API = "https://marine-api.open-meteo.com/v1/marine"


class WaveDataError(Exception):
    pass


def _cache_file(lat: float, lon: float, year: int) -> Path:
    return CACHE / f"{lat:.3f}_{lon:.3f}_{year}.csv"


def is_cached(lat: float, lon: float, year: int) -> bool:
    return _cache_file(lat, lon, year).exists()


def get_waves(lat: float, lon: float, year: int, allow_download: bool = True) -> pd.DataFrame:
    """Hourly significant wave height Hs (m) and mean wave period T (s) for one year."""
    f = _cache_file(lat, lon, year)
    if f.exists():
        return pd.read_csv(f, parse_dates=["time"])
    if not allow_download:
        raise WaveDataError("No saved data for this point. Connect to the internet or run prefetch.py.")
    try:
        r = requests.get(API, timeout=30, params={
            "latitude": lat, "longitude": lon,
            "hourly": "wave_height,wave_period",
            "start_date": f"{year}-01-01", "end_date": f"{year}-12-31",
            "timezone": "UTC",
        })
        r.raise_for_status()
        h = r.json()["hourly"]
    except (requests.RequestException, KeyError, ValueError) as e:
        raise WaveDataError(f"Could not download wave data: {e}") from e

    df = pd.DataFrame({"time": pd.to_datetime(h["time"]),
                       "Hs": h["wave_height"], "T": h["wave_period"]}).dropna()
    if len(df) < 24 * 30:
        raise WaveDataError("No wave data here. The point may be on land or too close to the coast: "
                            "click a little further out to sea.")
    CACHE.mkdir(parents=True, exist_ok=True)
    df.to_csv(f, index=False)
    return df
