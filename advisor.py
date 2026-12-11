"""AI advisor: explains WaveScout results in plain language with Google Gemini.

The key is read from Streamlit secrets (GEMINI_API_KEY) and never stored in the repo.
The advisor only sees the numbers the app computed; all calculations stay in energy.py.
"""
import streamlit as st

# Tried in order until one answers. GEMINI_MODEL in secrets overrides the list.
DEFAULT_MODELS = ["gemini-flash-latest", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"]

SYSTEM = (
    "You are the WaveScout advisor. You help island municipalities and ports understand whether "
    "wave energy is worth it at one site. Use ONLY the figures in the SITE RESULTS block. "
    "Never invent numbers, prices, subsidies, laws or studies. If the answer is not in the "
    "results, say you don't know and suggest what data would be needed. Do not redo the "
    "calculations; you may compare and explain the given numbers. Write for a mayor, not an "
    "engineer: short sentences, no formulas, no jargon. Answer in the language the user writes in. "
    "Remind the user, when relevant, that this is a first pre-feasibility estimate, not an "
    "engineering study."
)


class AdvisorUnavailable(Exception):
    """Raised with a friendly message when the advisor cannot answer."""


def _key():
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:  # no secrets file at all
        return None


def is_configured() -> bool:
    return bool(_key())


def site_context(site, lat, lon, year, dev, units, price, res, costs, verdict, months) -> str:
    """Plain-text summary of the app's results, the only facts the advisor may use."""
    payback = f"{res.payback_years:.1f} years" if res.payback_years else "never (savings do not cover running costs)"
    monthly = ", ".join(f"{months[m - 1]} {res.monthly_power.get(m, 0):.1f}" for m in range(1, 13))
    return (
        "SITE RESULTS\n"
        f"Site: {site} ({lat:.3f}, {lon:.3f}); wave data year: {year}\n"
        f"Device: {units} x {dev['name']} (rated {dev['rated_kw']} kW each)\n"
        f"Cost level: {costs['name']}; power price replaced: EUR {price:.2f}/kWh\n"
        f"Mean wave power: {res.mean_power_kw_m:.2f} kW per metre of wave front\n"
        f"Wave power by month (kW/m): {monthly}\n"
        f"Share of hours producing power: {res.operating_share:.0%}\n"
        f"Energy per year: {res.annual_kwh:,.0f} kWh; capacity factor {res.capacity_factor:.0%}\n"
        f"Investment: EUR {res.capex_eur:,.0f}; yearly savings after running costs: EUR {res.yearly_savings_eur:,.0f}\n"
        f"Simple payback: {payback}\n"
        f"If it replaces diesel: {res.co2_tonnes:,.0f} tonnes CO2 and {res.diesel_litres:,.0f} litres of diesel avoided per year\n"
        f"App verdict: {verdict}\n"
        "Verdict rules: Promising if payback <= 10 years, Borderline if <= 20, otherwise Weak or Not worth it.\n"
    )


@st.cache_resource(show_spinner=False)
def _client(key):
    from google import genai
    return genai.Client(api_key=key)


def ask(context: str, question: str, history=None) -> str:
    """Send one question about the site and return the advisor's answer."""
    key = _key()
    if not key:
        raise AdvisorUnavailable("The AI advisor is not set up yet: add GEMINI_API_KEY in the app's secrets.")
    from google.genai import errors, types

    contents = []
    for role, text in (history or [])[-6:]:
        contents.append(types.Content(role="user" if role == "user" else "model",
                                      parts=[types.Part(text=text)]))
    contents.append(types.Content(role="user", parts=[types.Part(text=f"{context}\nQUESTION: {question}")]))
    config = types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0.3, max_output_tokens=600)

    try:
        override = st.secrets.get("GEMINI_MODEL")
    except Exception:
        override = None
    models = [override] if override else DEFAULT_MODELS

    client = _client(key)
    for model in models:
        try:
            reply = client.models.generate_content(model=model, contents=contents, config=config)
            text = (reply.text or "").strip()
            if text:
                return text
        except errors.ClientError as e:
            if e.code == 404:  # model name not available, try the next one
                continue
            if e.code == 429:
                raise AdvisorUnavailable("The free AI quota is used up for now. Try again in a minute.") from e
            if e.code in (400, 401, 403):
                raise AdvisorUnavailable("The AI key was not accepted. Check GEMINI_API_KEY in the app's secrets.") from e
            raise AdvisorUnavailable("The AI advisor could not answer right now.") from e
        except Exception as e:  # network or server trouble
            raise AdvisorUnavailable("The AI advisor could not be reached right now.") from e
    raise AdvisorUnavailable("No available Gemini model answered. Set GEMINI_MODEL in the app's secrets.")


EXPLAIN = ("Explain these results in 4 to 5 short sentences: is it worth it here and why, "
           "which months are strongest, what the CO2 figure means, and what would improve the case.")
SUMMARY = ("Write a 3-sentence summary of these results for the top of a report to a mayor. "
           "Plain text, no bullet points, no markdown.")
