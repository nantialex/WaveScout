"""One-page PDF site report."""
import io
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#0B3C5D")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def build_pdf(site_name, lat, lon, year, dev, units, price, res, costs, ai_summary=None) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title=f"WaveScout report – {site_name}")
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], textColor=NAVY, alignment=0, fontSize=22)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=NAVY)
    body = ss["BodyText"]
    small = ParagraphStyle("small", parent=body, fontSize=8, textColor=colors.HexColor("#555555"))

    payback = f"{res.payback_years:.1f} years" if res.payback_years else "does not pay back at this price"
    story = [
        Paragraph("WaveScout – wave energy site report", h1),
        Paragraph(f"<b>{site_name}</b> · {lat:.3f}, {lon:.3f} · wave data {year} · created {date.today():%d %b %Y}", body),
        Spacer(1, 10),
    ]
    if ai_summary:
        safe = ai_summary.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        story += [Paragraph("In short", h2), Paragraph(safe, body),
                  Paragraph("Written by the WaveScout AI advisor (Google Gemini) from the figures below.", small)]
    story.append(Paragraph("Summary", h2))
    summary = [
        ["Mean wave power", f"{res.mean_power_kw_m:.2f} kW/m"],
        ["Device", f"{units} × {dev['name']}"],
        ["Hours producing power", f"{res.operating_share:.0%}"],
        ["Energy per year", f"{res.annual_kwh:,.0f} kWh"],
        ["Capacity factor", f"{res.capacity_factor:.0%}"],
        ["Investment ({})".format(costs["name"]), f"€{res.capex_eur:,.0f}"],
        ["Yearly savings (at €{:.2f}/kWh, after O&M)".format(price), f"€{res.yearly_savings_eur:,.0f}"],
        ["Simple payback", payback],
        ["CO2 avoided per year (if it replaces diesel)", f"{res.co2_tonnes:,.0f} tonnes"],
        ["Diesel not burned per year", f"{res.diesel_litres:,.0f} litres"],
    ]
    story.append(_table(summary, [9 * cm, 7 * cm]))
    story += [Spacer(1, 10), Paragraph("Month by month", h2)]
    monthly = [["Month", "Mean wave power (kW/m)", "Energy (kWh)"]]
    for m in range(1, 13):
        monthly.append([MONTHS[m - 1],
                        f"{res.monthly_power.get(m, 0):.2f}",
                        f"{res.monthly_energy.get(m, 0):,.0f}"])
    story.append(_table(monthly, [3 * cm, 6.5 * cm, 6.5 * cm], header=True))
    story += [
        Spacer(1, 12),
        Paragraph(
            "Method: hourly wave height and period from the Open-Meteo Marine API; wave power "
            "P = 0.49 × Hs² × T (deep-water approximation); device output = P × capture width × "
            "efficiency, capped at rated power, only within the device's working wave heights. "
            f"Device figures: {dev.get('source', 'illustrative')}. Costs: {costs['source']}. CO2 and diesel: UNFCCC AM-Tool-33 (0.8 kg CO2 and 0.25 kg diesel per kWh).", small),
        Spacer(1, 4),
        Paragraph("This is a first, pre-feasibility estimate, not an engineering study. "
                  "Confirm with site measurements before any investment.", small),
    ]
    doc.build(story)
    return buf.getvalue()


def _table(rows, widths, header=False):
    t = Table(rows, colWidths=widths)
    style = [("FONTSIZE", (0, 0), (-1, -1), 10),
             ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#EEF4F7")]),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 5)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    t.setStyle(TableStyle(style))
    return t
