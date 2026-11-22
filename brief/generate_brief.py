"""Build the one-page internet-use data brief from the analysis CSVs."""

import csv
from decimal import Decimal
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
SOURCE = "https://data.worldbank.org/indicator/IT.NET.USER.ZS"

WIDTH, HEIGHT = A4
INK = HexColor("#152A3B")
MUTED = HexColor("#425668")
ACCENT = HexColor("#006C68")
LINE = HexColor("#D8E4E8")
PALE = HexColor("#EAF4F2")
SUBTLE = HexColor("#F3F6F8")
OLDER = HexColor("#596E83")
FONT = "Helvetica"
BOLD = "Helvetica-Bold"


def label(pdf, text, x, top, size=10, color=INK, font=FONT, right=False):
    pdf.setFont(font, size)
    pdf.setFillColor(color)
    draw = pdf.drawRightString if right else pdf.drawString
    draw(x, HEIGHT - top, text)


def paragraph(pdf, text, x, top, width, size=10.5, leading=15):
    style = ParagraphStyle(
        name="Brief body", fontName=FONT, fontSize=size, leading=leading,
        textColor=MUTED, alignment=TA_LEFT,
    )
    block = Paragraph(text, style)
    _, block_height = block.wrap(width, HEIGHT)
    block.drawOn(pdf, x, HEIGHT - top - block_height)


def line(pdf, x1, x2, top, color=LINE):
    pdf.setStrokeColor(color)
    pdf.setLineWidth(0.7)
    pdf.line(x1, HEIGHT - top, x2, HEIGHT - top)


def marker(pdf, x, top, color, filled):
    pdf.setStrokeColor(color)
    pdf.setFillColor(color if filled else white)
    pdf.setLineWidth(1.3)
    pdf.circle(x, HEIGHT - top, 3.7, fill=1, stroke=1)


def metric(pdf, x, box_width, number, title, detail, background):
    pdf.setFillColor(background)
    pdf.roundRect(x, HEIGHT - 273, box_width, 80, 9, fill=1, stroke=0)
    label(pdf, title, x + 15, 213, 10, MUTED, BOLD)
    label(pdf, number, x + 15, 241, 24, INK, BOLD)
    label(pdf, detail, x + 15, 258, 9.4, MUTED)


def load_summary():
    with (RESULTS / "latest_common_year.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    years = {(row["baseline_year"], row["comparison_year"]) for row in rows}
    if len(rows) != 6 or len({row["iso3"] for row in rows}) != 6 or len(years) != 1:
        raise ValueError("Expected six distinct countries with a common baseline and comparison year.")
    for row in rows:
        row["baseline"] = Decimal(row["baseline_pct"])
        row["latest"] = Decimal(row["comparison_pct"])
        row["change"] = Decimal(row["change_pp"])
    return sorted(rows, key=lambda row: row["latest"], reverse=True), next(iter(years))


def draw_chart(pdf, rows, baseline_year, latest_year):
    left, right = 138, 449
    def chart_x(rate):
        return left + (right - left) * float(rate) / 100

    label(pdf, "Internet use as a share of the population", 44, 315, 15, INK, BOLD)
    marker(pdf, 49, 338, OLDER, False)
    label(pdf, baseline_year, 59, 341, 9.5, MUTED)
    marker(pdf, 104, 338, ACCENT, True)
    label(pdf, latest_year, 114, 341, 9.5, MUTED)
    label(pdf, "Change (pp)", 550, 367, 9.5, MUTED, BOLD, right=True)

    pdf.setStrokeColor(LINE)
    pdf.setLineWidth(0.65)
    for tick in (0, 25, 50, 75, 100):
        x = chart_x(tick)
        pdf.line(x, HEIGHT - 375, x, HEIGHT - 578)
        label(pdf, f"{tick}%", x + 12, 367, 8.8, MUTED, right=True)

    for index, row in enumerate(rows):
        top = 390 + index * 35
        x1, x2 = chart_x(row["baseline"]), chart_x(row["latest"])
        label(pdf, row["country"], 44, top + 4, 10.4, INK, BOLD)
        line(pdf, x1, x2, top, HexColor("#8DBAB6"))
        marker(pdf, x1, top, OLDER, False)
        marker(pdf, x2, top, ACCENT, True)
        label(pdf, f"{row['latest']:.1f}%", x2 + 8, top + 4, 9.4, ACCENT, BOLD)
        label(pdf, f"+{row['change']:.1f}", 550, top + 4, 10, INK, BOLD, right=True)


def main():
    rows, (baseline_year, latest_year) = load_summary()
    early = [row["baseline"] for row in rows]
    recent = [row["latest"] for row in rows]
    initial_gap = max(early) - min(early)
    latest_gap = max(recent) - min(recent)
    largest = max(rows, key=lambda row: row["change"])

    pdf = canvas.Canvas(str(HERE / "southeast-asia-internet-use-brief.pdf"), pagesize=A4, invariant=1)
    pdf.setTitle("Internet use in six Southeast Asian countries")
    pdf.setSubject("One-page comparison of World Bank internet-use data")
    label(pdf, "DATA BRIEF", 44, 52, 10, ACCENT, BOLD)
    label(pdf, f"{baseline_year}-{latest_year}", 550, 52, 10, MUTED, BOLD, right=True)
    label(pdf, "Internet use in six", 44, 96, 33, INK, BOLD)
    label(pdf, "Southeast Asian countries", 44, 132, 33, INK, BOLD)
    paragraph(
        pdf,
        f"Internet use increased in every country in the sample. The difference between the highest "
        f"and lowest national rates narrowed by {initial_gap - latest_gap:.1f} percentage points.",
        44, 148, 500, size=12, leading=17,
    )
    metric(pdf, 44, 245, f"{initial_gap:.1f} to {latest_gap:.1f} pp",
           "Spread between highest and lowest rates", f"{baseline_year} to {latest_year}", PALE)
    metric(pdf, 302, 248, f"+{largest['change']:.1f} pp",
           f"Largest gain: {largest['country']}", f"{largest['baseline']:.1f}% to {largest['latest']:.1f}%", SUBTLE)

    draw_chart(pdf, rows, baseline_year, latest_year)
    line(pdf, 44, 550, 600)
    label(pdf, "How to read the comparison", 44, 626, 13, INK, BOLD)
    paragraph(
        pdf,
        f"{latest_year} is the latest year with a value for every country in the sample. "
        "The 2025 rows were blank for all six in this snapshot. "
        "Percentage-point changes compare each country's own baseline and endpoint.",
        44, 636, 502,
    )
    paragraph(
        pdf,
        "The sample covers six selected countries. National averages can hide differences within "
        "countries, and the indicator measures use. Affordability and connection quality require other measures.",
        44, 688, 502,
    )

    line(pdf, 44, 550, 752)
    label(pdf, "Source: World Bank World Development Indicators, IT.NET.USER.ZS", 44, 771, 9, ACCENT, BOLD)
    pdf.linkURL(SOURCE, (44, HEIGHT - 774, 343, HEIGHT - 760), relative=0)
    label(pdf, "Underlying data: ITU World Telecommunication/ICT Indicators Database", 44, 789, 9, MUTED)
    label(pdf, "Data retrieved 22 November 2026", 550, 789, 9, MUTED, right=True)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
