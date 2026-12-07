"""Download and save the wave data of the demo sites, so the demo works offline.

Run once at home, with internet:   python prefetch.py
"""
from sites import SITES
from waves import WaveDataError, get_waves

YEARS = [2024]

for name, (lat, lon) in SITES.items():
    for year in YEARS:
        try:
            df = get_waves(lat, lon, year)
            print(f"OK   {name} {year}: {len(df)} hours")
        except WaveDataError as e:
            print(f"FAIL {name} {year}: {e}")
