"""WaveScout – is wave energy worth it here?

Run:  streamlit run app.py
"""
import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from energy import DIESEL, assess, load_cost_scenarios, load_devices
from report import MONTHS, build_pdf
from sites import SITES
from waves import WaveDataError, get_waves

NAVY, TEAL, AMBER = "#0B3C5D", "#0E8FA3", "#F2A93B"

st.set_page_config(page_title="WaveScout", page_icon="🌊", layout="wide")
st.markdown(f"<h1 style='color:{NAVY};margin-bottom:0'>Wave<span style='color:{TEAL}'>Scout</span></h1>"
            "<p style='color:#3F5566;margin-top:0'>Is wave energy worth it here? Click a point in the sea.</p>",
            unsafe_allow_html=True)

devices = load_devices()
scenarios = load_cost_scenarios()
if "point" not in st.session_state:
    name, (lat, lon) = next(iter(SITES.items()))
    st.session_state.point = {"name": name, "lat": lat, "lon": lon}

# ---------- sidebar: inputs ----------
with st.sidebar:
    st.header("Settings")
    preset = st.selectbox("Ready-made site", ["— choose —"] + list(SITES))
    if preset != "— choose —" and preset != st.session_state.point["name"]:
        lat, lon = SITES[preset]
        st.session_state.point = {"name": preset, "lat": lat, "lon": lon}
    year = st.selectbox("Year of wave data", [2024, 2023, 2022])
    dev_key = st.selectbox("Wave device", list(devices), format_func=lambda k: devices[k]["name"])
    dev = devices[dev_key]
    units = st.slider("Number of devices", 1, 20, 5)
    sc_key = st.radio("Cost level", list(scenarios), format_func=lambda k: scenarios[k]["name"])
    costs = scenarios[sc_key]
    price = st.number_input("Power cost you replace (€/kWh)", 0.05, 1.00, 0.25, 0.01,
                            help="For islands that run on diesel, use the local generation cost.")
    offline = st.toggle("Offline mode (saved data only)", value=False)
    with st.expander("Sources of the device and cost figures"):
        st.caption(f"**Device:** {dev['source']}")
        st.caption(f"**Costs:** {costs['source']}")
        st.caption("**CO₂ and diesel:** " + DIESEL["source"])

# ---------- map ----------
left, right = st.columns([1.1, 1])
with left:
    p = st.session_state.point
    m = folium.Map(location=[37.6, 24.8], zoom_start=6, tiles="OpenStreetMap", scrollWheelZoom=False)
    for name, (la, lo) in SITES.items():
        folium.CircleMarker([la, lo], radius=6, color=NAVY, fill=True, fill_opacity=0.8,
                            tooltip=name).add_to(m)
    folium.Marker([p["lat"], p["lon"]], tooltip=p["name"],
                  icon=folium.Icon(color="orange", icon="tint")).add_to(m)
    clicked = st_folium(m, height=520, use_container_width=True, returned_objects=["last_clicked"])
    c = (clicked or {}).get("last_clicked")
    if c:
        new = (round(c["lat"], 3), round(c["lng"], 3))
        if new != (round(p["lat"], 3), round(p["lon"], 3)):
            st.session_state.point = {"name": f"Point {new[0]}, {new[1]}", "lat": new[0], "lon": new[1]}
            st.rerun()

# ---------- results ----------
with right:
    p = st.session_state.point
    st.subheader(p["name"])
    try:
        with st.spinner("Getting a year of wave data…"):
            df = get_waves(p["lat"], p["lon"], year, allow_download=not offline)
    except WaveDataError as e:
        st.warning(str(e))
        st.stop()

    res = assess(df, dev, units, price, costs)
    payback = f"{res.payback_years:.1f} yrs" if res.payback_years else "never"
    tiles = [("Wave power", f"{res.mean_power_kw_m:.1f} kW/m"),
             ("Energy / year", f"{res.annual_kwh / 1000:,.0f} MWh"),
             ("Payback", payback),
             ("Hours producing", f"{res.operating_share:.0%}"),
             ("Capacity factor", f"{res.capacity_factor:.0%}"),
             ("Investment", f"€{res.capex_eur / 1000:,.0f}k"),
             ("CO₂ avoided / year", f"{res.co2_tonnes:,.0f} t"),
             ("Diesel saved / year", f"{res.diesel_litres / 1000:,.0f}k L")]
    cards = "".join(
        f"<div style='background:#F2F7F9;border-radius:10px;padding:10px 12px'>"
        f"<div style='font-size:13px;color:#3F5566'>{label}</div>"
        f"<div style='font-size:21px;font-weight:600;color:{NAVY};white-space:nowrap'>{value}</div></div>"
        for label, value in tiles)
    st.markdown("<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(105px,1fr));"
                f"gap:10px;margin-bottom:12px'>{cards}</div>", unsafe_allow_html=True)

    if res.payback_years is None:
        verdict, color = "Not worth it at this power price.", "#C4372F"
    elif res.payback_years <= 10:
        verdict, color = "Promising: worth a detailed study.", "#1F8A5B"
    elif res.payback_years <= 20:
        verdict, color = "Borderline: depends on funding and power price.", "#B7791F"
    else:
        verdict, color = "Weak: payback too long.", "#C4372F"
    st.markdown(f"<div style='padding:10px 14px;border-radius:8px;background:{color}1A;"
                f"color:{color};font-weight:600'>{verdict}</div>", unsafe_allow_html=True)

    fig = go.Figure()
    fig.add_bar(x=MONTHS, y=[res.monthly_power.get(i, 0) for i in range(1, 13)],
                marker_color=TEAL, name="kW/m")
    fig.update_layout(title="Mean wave power by month (kW/m)", height=280,
                      margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

    pdf = build_pdf(p["name"], p["lat"], p["lon"], year, dev, units, price, res, costs)
    st.download_button("⬇ Download site report (PDF)", pdf,
                       file_name=f"WaveScout_{p['name'].replace(' ', '_')}.pdf",
                       mime="application/pdf", type="primary")

# ---------- compare saved sites ----------
st.divider()
st.subheader("Compare the ready-made sites")
rows = []
for name, (la, lo) in SITES.items():
    try:
        site_df = get_waves(la, lo, year, allow_download=not offline)
    except WaveDataError:
        continue
    r = assess(site_df, dev, units, price, costs)
    rows.append({"Site": name, "Wave power (kW/m)": round(r.mean_power_kw_m, 2),
                 "MWh / year": round(r.annual_kwh / 1000, 1),
                 "CO₂ avoided (t/yr)": round(r.co2_tonnes),
                 "Payback (yrs)": f"{r.payback_years:.1f}" if r.payback_years else "never"})
if rows:
    st.dataframe(pd.DataFrame(rows).sort_values("Wave power (kW/m)", ascending=False),
                 hide_index=True, use_container_width=True)
else:
    st.caption("No wave data available right now for the ready-made sites.")

st.caption("WaveScout gives a first, pre-feasibility estimate from free ocean data (Open-Meteo Marine). "
           "Not an engineering study.")
