"""Wave power, device output and payback.

All results are a first, pre-feasibility estimate, not an engineering study.
"""
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

DEVICES_FILE = Path(__file__).resolve().parent / "devices.json"
RHO_G2_OVER_64PI = 0.49  # kW / (m^3 s) – deep-water wave power: P = 0.49 * Hs^2 * T


def load_devices() -> dict:
    return json.loads(DEVICES_FILE.read_text(encoding="utf-8"))["devices"]


def load_diesel_factors() -> dict:
    return json.loads(DEVICES_FILE.read_text(encoding="utf-8"))["diesel_replacement"]


def load_cost_scenarios() -> dict:
    return json.loads(DEVICES_FILE.read_text(encoding="utf-8"))["cost_scenarios"]


def wave_power(df: pd.DataFrame) -> pd.Series:
    """Wave power per metre of wave front (kW/m) for every hour.

    Uses the deep-water formula with the mean period as an approximation of the
    energy period; near the coast it overestimates a little.
    """
    return RHO_G2_OVER_64PI * df["Hs"] ** 2 * df["T"]


def device_output(df: pd.DataFrame, dev: dict, units: int = 1) -> pd.Series:
    """Electrical output (kW) of `units` devices for every hour."""
    p = wave_power(df)
    works = (df["Hs"] >= dev["hs_min_m"]) & (df["Hs"] <= dev["hs_max_m"])
    per_unit = (p * dev["capture_width_m"] * dev["efficiency"]).clip(upper=dev["rated_kw"])
    return per_unit.where(works, 0.0) * units


DIESEL = load_diesel_factors()


@dataclass
class Result:
    mean_power_kw_m: float
    monthly_power: pd.Series      # mean kW/m per month
    monthly_energy: pd.Series     # kWh per month
    operating_share: float        # share of hours the device produces
    annual_kwh: float
    capacity_factor: float
    capex_eur: float
    yearly_savings_eur: float
    payback_years: float | None
    hours: int
    co2_tonnes: float            # CO2 avoided per year if the energy replaces diesel
    diesel_litres: float         # diesel not burned per year


def assess(df: pd.DataFrame, dev: dict, units: int, price_eur_kwh: float, costs: dict) -> Result:
    p = wave_power(df)
    out = device_output(df, dev, units)
    hours = len(df)
    # scale to a full year if some hours are missing
    annual_kwh = float(out.sum()) * (8760 / hours)
    month = df["time"].dt.month
    capex = dev["rated_kw"] * costs["capex_eur_per_kw"] * units
    savings = annual_kwh * price_eur_kwh - dev["rated_kw"] * costs["opex_eur_per_kw_year"] * units
    return Result(
        mean_power_kw_m=float(p.mean()),
        monthly_power=p.groupby(month).mean(),
        monthly_energy=out.groupby(month).sum(),
        operating_share=float((out > 0).mean()),
        annual_kwh=annual_kwh,
        capacity_factor=annual_kwh / (dev["rated_kw"] * units * 8760),
        capex_eur=capex,
        yearly_savings_eur=savings,
        payback_years=(capex / savings) if savings > 0 else None,
        hours=hours,
        co2_tonnes=annual_kwh * DIESEL["kg_co2_per_kwh"] / 1000,
        diesel_litres=annual_kwh * DIESEL["kg_diesel_per_kwh"] / DIESEL["diesel_kg_per_litre"],
    )
