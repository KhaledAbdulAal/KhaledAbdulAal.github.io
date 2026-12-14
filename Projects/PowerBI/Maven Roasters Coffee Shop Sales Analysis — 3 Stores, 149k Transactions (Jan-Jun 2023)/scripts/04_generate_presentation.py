"""
Step 5: Generate 12-Slide Executive PowerPoint Presentation
(presentation/Maven_Roasters_BI_Presentation.pptx) using verified data and screenshots.
"""

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
REPORT_JSON = ROOT / "data" / "validation_report.json"
SHOTS = ROOT / "screenshots"
OUT_DIR = ROOT / "presentation"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PPTX = OUT_DIR / "Maven_Roasters_BI_Presentation.pptx"

with open(REPORT_JSON, "r", encoding="utf-8") as f:
    DATA = json.load(f)

C_DARK = RGBColor(0x3B, 0x2F, 0x2F)
C_ESPRESSO = RGBColor(0x5C, 0x40, 0x33)
C_CREAM = RGBColor(0xF5, 0xF0, 0xE8)
C_CARAMEL = RGBColor(0xC6, 0x8E, 0x4F)
C_BEIGE = RGBColor(0xE8, 0xDC, 0xC8)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_GREEN = RGBColor(0x2E, 0x7D, 0x32)
C_MUTED = RGBColor(0x6E, 0x5A, 0x4F)
FONT = "Segoe UI"


def set_bg(slide, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, slide_num: int):
    set_bg(slide, C_CREAM)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.88))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_DARK
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.88), Inches(13.333), Inches(0.05))
    accent.fill.solid()
    accent.fill.fore_color.rgb = C_CARAMEL
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.10), Inches(11.5), Inches(0.70))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = FONT
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_BEIGE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.45), Inches(7.15), Inches(11.0), Inches(0.28))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Maven Roasters BI Solution  |  Source: Maven Analytics Coffee Shop Sales (Jan–Jun 2023)"
    fp.font.name = FONT
    fp.font.size = Pt(9)
    fp.font.color.rgb = C_MUTED

    sn = slide.shapes.add_textbox(Inches(12.2), Inches(7.15), Inches(0.75), Inches(0.28))
    sp = sn.text_frame.paragraphs[0]
    sp.alignment = PP_ALIGN.RIGHT
    sp.text = f"{slide_num} / 12"
    sp.font.name = FONT
    sp.font.size = Pt(9.5)
    sp.font.bold = True
    sp.font.color.rgb = C_ESPRESSO


def add_card(slide, x, y, w, h, title=None, bullets=None, bg_color=C_WHITE, accent_color=C_CARAMEL, title_size=13.5, body_size=10.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = C_BEIGE
    card.line.width = Pt(1)

    if accent_color:
        acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.06), Inches(0.06), Inches(h - 0.12))
        acc.fill.solid()
        acc.fill.fore_color.rgb = accent_color
        acc.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.10), Inches(w - 0.28), Inches(h - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    if title:
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT
        p.font.size = Pt(title_size)
        p.font.bold = True
        p.font.color.rgb = C_DARK
        p.space_after = Pt(5)
        first = False
    if bullets:
        for b in bullets:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = f"•  {b}"
            p.font.name = FONT
            p.font.size = Pt(body_size)
            p.font.color.rgb = C_ESPRESSO
            p.space_after = Pt(4)


def add_styled_table(slide, x, y, w, h, headers, rows, col_widths=None):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for ci, cw in enumerate(col_widths):
            tbl.columns[ci].width = Inches(cw)

    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_DARK
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = htxt
        p.font.name = FONT
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for ri, rvals in enumerate(rows):
        bg_c = C_CREAM if ri % 2 == 0 else C_WHITE
        for ci, val in enumerate(rvals):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT
            p.font.size = Pt(9.5)
            p.font.bold = (ci == 0)
            p.font.color.rgb = C_DARK


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    kpis = DATA["core_kpis"]
    monthly = DATA["monthly"]
    stores = DATA["stores"]

    # SLIDE 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_DARK)
    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = C_CARAMEL
    stripe.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.75), Inches(11.4), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "MAVEN ROASTERS"
    p.font.name = FONT
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_CARAMEL

    p2 = tf.add_paragraph()
    p2.text = "Coffee Shop Sales Analysis &\nBusiness Intelligence Solution"
    p2.font.name = FONT
    p2.font.size = Pt(40)
    p2.font.bold = True
    p2.font.color.rgb = C_WHITE
    p2.space_before = Pt(10)
    p2.space_after = Pt(16)

    p3 = tf.add_paragraph()
    p3.text = "End-to-End Power Query, Star Schema Modeling, DAX Analytics & Executive Storytelling\n3 NYC Locations  •  149,116 Transactions  •  Jan 2023 – Jun 2023"
    p3.font.name = FONT
    p3.font.size = Pt(15)
    p3.font.color.rgb = C_BEIGE

    # Bottom pills on Slide 1
    for idx, txt in enumerate(["$698,812.33 Revenue", "214,470 Units Sold", "+103.8% H1 Growth", "34 DAX Measures"]):
        pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9 + idx * 2.85), Inches(5.85), Inches(2.6), Inches(0.55))
        pill.adjustments[0] = 0.2
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_ESPRESSO
        pill.line.color.rgb = C_CARAMEL
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = ptf.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        pp.text = txt
        pp.font.name = FONT
        pp.font.size = Pt(12)
        pp.font.bold = True
        pp.font.color.rgb = C_WHITE

    # SLIDE 2: Executive Summary & 6 Headline KPI Cards
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Executive Summary & Headline KPIs", "Six-month top-line snapshot across Hell's Kitchen, Astoria, and Lower Manhattan", 2)

    kpi_grid = [
        ("TOTAL REVENUE", f"${kpis['total_revenue']:,.2f}", f"Avg Daily: ${kpis['average_daily_revenue']:,.2f} across 181 days", C_DARK),
        ("TOTAL TRANSACTIONS", f"{kpis['total_transactions']:,}", f"Avg Daily: {kpis['average_daily_transactions']:,.1f} transactions/day", C_ESPRESSO),
        ("TOTAL QUANTITY SOLD", f"{kpis['total_quantity_sold']:,}", f"Avg Items/Tx: {kpis['average_items_per_transaction']:.2f} units", C_CARAMEL),
        ("AVG TRANSACTION VALUE", f"${kpis['average_transaction_value']:.2f}", f"Weighted Avg Unit Price: ${kpis['average_selling_price']:.2f}", C_DARK),
        ("H1 REVENUE EXPANSION", f"+{DATA['six_month_revenue_growth_pct']:.1f}%", "Jan ($81.7K) -> Jun ($166.5K); +6.2% MoM in Jun", C_GREEN),
        ("MORNING RUSH SHARE", "55.6%", "$388.3K earned 6–11 AM; 8–10 AM alone = 36.7%", C_CARAMEL),
    ]
    for i, (lbl, val, sub, acc) in enumerate(kpi_grid):
        col = i % 3
        row = i // 3
        kx = 0.45 + col * 4.20
        ky = 1.15 + row * 1.92
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(kx), Inches(ky), Inches(4.00), Inches(1.72))
        card.adjustments[0] = 0.05
        card.fill.solid()
        card.fill.fore_color.rgb = C_WHITE
        card.line.color.rgb = C_BEIGE
        bar = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(kx), Inches(ky + 0.08), Inches(0.08), Inches(1.56))
        bar.fill.solid()
        bar.fill.fore_color.rgb = acc
        bar.line.fill.background()

        tb = s2.shapes.add_textbox(Inches(kx + 0.22), Inches(ky + 0.16), Inches(3.65), Inches(1.42))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = lbl
        p1.font.name = FONT; p1.font.size = Pt(10.5); p1.font.bold = True; p1.font.color.rgb = C_MUTED
        p2 = tf.add_paragraph()
        p2.text = val
        p2.font.name = FONT; p2.font.size = Pt(28); p2.font.bold = True; p2.font.color.rgb = acc
        p2.space_before = Pt(4); p2.space_after = Pt(6)
        p3 = tf.add_paragraph()
        p3.text = sub
        p3.font.name = FONT; p3.font.size = Pt(10); p3.font.color.rgb = C_ESPRESSO

    add_card(
        s2, 0.45, 5.05, 12.43, 1.88,
        "Executive Takeaway",
        [
            "Volume-led growth: Transaction volume doubled (+104.2% Jan to Jun) while Average Transaction Value stayed tightly anchored ($4.65–$4.72).",
            "Balanced 3-store footprint: Hell's Kitchen ($236.5K), Astoria ($232.2K), and Lower Manhattan ($230.1K) each contribute 32.9%–33.8% of total revenue.",
            "Analytical Transparency: Dataset excludes COGS and operating costs; all insights evaluate top-line revenue, volume, and pricing rather than profit margins."
        ],
        bg_color=C_BEIGE, accent_color=C_DARK, title_size=13, body_size=10.5
    )

    # SLIDE 3: Business Problem & Analytical Scope
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Business Problem, Scope & Analytical Pillars", "Transforming 149,116 raw POS records into a four-pillar management decision system", 3)

    pillars = [
        ("1. Sales Performance", [
            "Track overall revenue, transactions, units sold, ATV, and ASP.",
            "Measure 6-month trajectory and Month-over-Month (MoM) velocity.",
            "Separate true demand growth from calendar-day distortions (e.g., 28-day Feb)."
        ]),
        ("2. Time-Based Demand", [
            "Pinpoint peak operating hours and low-demand shoulder windows.",
            "Compare Monday–Sunday revenue vs. transaction volume.",
            "Evaluate Weekday vs. Weekend parity on a normalized per-day basis."
        ]),
        ("3. Product Performance", [
            "Quantify category contribution % across 9 categories and 80 SKUs.",
            "Contrast top revenue drivers vs. top volume items (ASP gap).",
            "Surface slow-moving retail goods and high-volume/low-price add-ons."
        ]),
        ("4. Store Performance", [
            "Rank Hell's Kitchen, Astoria, and Lower Manhattan across KPIs.",
            "Compare store-specific hourly demand and operating hours.",
            "Identify neighborhood category strengths and merchandising gaps."
        ]),
    ]
    for i, (ptitle, pbul) in enumerate(pillars):
        col = i % 2
        row = i // 2
        add_card(s3, 0.45 + col * 6.32, 1.15 + row * 2.40, 6.10, 2.22, ptitle, pbul, accent_color=C_CARAMEL if i % 2 == 0 else C_DARK, title_size=14, body_size=10.5)

    add_card(
        s3, 0.45, 6.02, 12.43, 0.95,
        "Data Governance & Scope Note",
        ["Source: Maven Analytics Coffee Shop Sales (Jan 1 – Jun 30, 2023). No COGS, labor, or rent data exists in the source file — profit/margin calculations are intentionally omitted."],
        bg_color=C_BEIGE, accent_color=C_ESPRESSO, title_size=11.5, body_size=10
    )

    # SLIDE 4: Data Preparation & Quality Audit
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Data Preparation & Quality Audit (Power Query)", "Zero rows deleted — reproducible cleaning, typing, and four critical QA discoveries", 4)

    qa_rows = [
        ["Missing / Null / Blank Values", "0 nulls, 0 empty strings across all 11 columns", "No imputation needed; strict type casting applied"],
        ["Duplicate Rows & IDs", "0 full-row duplicates; 0 duplicate TransactionIDs", "Confirmed TransactionID as clean fact grain"],
        ["TransactionID Sequence Gaps", "340 missing IDs across 1..149,456 (e.g., 3252–3271)", "Voided POS tickets; kept original IDs for audit trail"],
        ["Trailing / Leading Whitespace", "1,952 rows in product_detail had extra spaces", "Applied Text.Trim() across all text columns"],
        ["Multi-Price Product IDs", "15 SKUs have 2–4 prices (Lower Manhattan +25% pastries; Decaf $12–$28)", "Kept UnitPrice in FactSales (not DimProduct)"],
        ["High-Value Outliers (>= $50)", "10 recurring $360 Civet Cat orders (Hell's Kitchen, 17th) + 5 mug orders", "Preserved intact as valid bulk/wholesale purchases"],
        ["Source Spelling Variants", "'Jamacian Coffee River' (1 SKU) & 'Columbian Medium Roast' (4 SKUs)", "Documented; preserved raw names for 1:1 traceability"],
    ]
    add_styled_table(
        s4, 0.45, 1.15, 12.43, 4.45,
        ["Audit Check", "Observed Finding in Raw Dataset", "Power Query & Modeling Decision"],
        qa_rows,
        col_widths=[2.7, 5.2, 4.53]
    )

    add_card(
        s4, 0.45, 5.78, 12.43, 1.18,
        "100% Reconciliation Verified",
        [
            "Raw Coffee Shop Sales.xlsx == Cleaned Star Schema (FactSales.csv & Coffee_Shop_Sales_Cleaned.xlsx): 149,116 rows  |  214,470 units  |  $698,812.33 revenue.",
            "Derived attributes: Revenue = TransactionQty * UnitPrice, TimeKey, 15 DimDate calendar attributes, and 9 DimTime daypart attributes."
        ],
        bg_color=C_BEIGE, accent_color=C_GREEN, title_size=12.5, body_size=10
    )

    # SLIDE 5: Star Schema Data Model & DAX Architecture
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Star Schema Data Model & DAX Architecture", "5-table dimensional model + dedicated _Measures table (34 DAX measures)", 5)
    s5.shapes.add_picture(str(SHOTS / "data_model_star_schema.png"), Inches(0.45), Inches(1.10), width=Inches(8.35))

    add_card(
        s5, 8.98, 1.10, 3.90, 2.85,
        "Model Design Highlights",
        [
            "4 single-direction (1 -> *) relationships; zero bidirectional ambiguity.",
            "DimDate marked as Official Date Table (181 continuous days).",
            "Product Hierarchy: Category -> Type -> Detail for native drill-down.",
            "Technical FK & numeric sort columns hidden from Report View."
        ],
        accent_color=C_DARK, title_size=12.5, body_size=9.8
    )
    add_card(
        s5, 8.98, 4.08, 3.90, 2.85,
        "34 DAX Measures (5 Folders)",
        [
            "01 Core KPIs (9): Revenue, Tx, Qty, ATV, Items/Tx, ASP, Daily Avg.",
            "02 Time Intel (7): Prev Month, MoM Growth %, MTD, Running Total.",
            "03 Product (6): Contribution % via ALLSELECTED & RANKX.",
            "04 Store (5) & 05 Dynamic UX (7): Dynamic titles & conditional hex."
        ],
        accent_color=C_CARAMEL, title_size=12.5, body_size=9.8
    )

    # SLIDE 6: Sales Performance & Executive Overview
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Page 1: Executive Overview & Sales Trajectory", "Revenue doubled (+103.8%) from Jan to Jun; daily run-rate grew even in February", 6)
    s6.shapes.add_picture(str(SHOTS / "page1_executive_overview.png"), Inches(0.45), Inches(1.10), width=Inches(8.55))
    add_card(
        s6, 9.15, 1.10, 3.73, 5.82,
        "Key Sales Findings",
        [
            "H1 Total: $698,812.33 across 149,116 transactions ($4.69 ATV).",
            "February Calendar Illusion: Total rev dipped -6.8% ($81.7K -> $76.1K), but daily average actually ROSE +3.2% ($2,635 -> $2,719/day) due to 28 vs 31 days.",
            "Spring Surge: Mar (+29.8%), Apr (+20.3%), May (+31.8%), and Jun (+6.2%) pushed daily revenue to $5,550/day in June.",
            "Growth was 100% volume-driven (+104.2% tx Jan -> Jun) while ATV held steady ($4.65–$4.72)."
        ],
        accent_color=C_CARAMEL, title_size=13, body_size=10
    )

    # SLIDE 7: Time-Based Demand & Peak Hours
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Page 2: Time-Based Demand & Peak Hour Patterns", "8–10 AM drives 36.7% of revenue; Weekday vs. Weekend daily averages are nearly identical", 7)
    s7.shapes.add_picture(str(SHOTS / "page2_sales_time_analysis.png"), Inches(0.45), Inches(1.10), width=Inches(8.55))
    add_card(
        s7, 9.15, 1.10, 3.73, 5.82,
        "Temporal Insights",
        [
            "Morning Dominance: 6–11 AM generates $388.3K (55.6% of total sales); Afternoon 29.3%; Evening 15.1%.",
            "Golden 3-Hour Rush (8–10 AM): $256.5K (36.7% rev), peaking at 10:00 AM ($88.7K, 18,545 tx).",
            "Day-of-Week Parity: Mon ($101.7K) & Fri ($101.4K) lead totals; Sat looks lower ($96.9K) partly due to 25 Saturdays vs 26 of other days.",
            "Weekday vs Weekend Daily Avg: $3,874/day (827 tx/d) vs $3,828/day (816 tx/d) — just 1.2% apart!"
        ],
        accent_color=C_DARK, title_size=13, body_size=10
    )

    # SLIDE 8: Product & Category Performance
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Page 3: Product & Category Performance", "Coffee & Tea deliver 66.7% of revenue while Flavours expose a high-volume / low-ASP gap", 8)
    s8.shapes.add_picture(str(SHOTS / "page3_product_performance.png"), Inches(0.45), Inches(1.10), width=Inches(8.55))
    add_card(
        s8, 9.15, 1.10, 3.73, 5.82,
        "Merchandising Insights",
        [
            "Core Anchors: Coffee ($270.0K, 38.6%) and Tea ($196.4K, 28.1%) combine for 66.7% of revenue and 74.1% of units.",
            "Top Revenue SKUs: Sustainably Grown Organic Lg ($21.2K) and Dark chocolate Lg ($21.0K) Hot Chocolates lead.",
            "Volume vs Revenue Paradox: Earl Grey Rg is #1 in volume (4,708 units) at $2.50 ASP; Flavours sell 10,511 units (4.9% qty) for just $8.4K (1.2% rev, $0.80 ASP).",
            "Slow Movers: Bottom 10 retail packaged items move <1 unit/day chain-wide (118–153 units over 6 months)."
        ],
        accent_color=C_CARAMEL, title_size=13, body_size=10
    )

    # SLIDE 9: Store Location Comparison
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Page 4: Store Location Comparison & Operating Dynamics", "Three distinct NYC neighborhood profiles despite <1.9% spread between #1 and #3", 9)
    s9.shapes.add_picture(str(SHOTS / "page4_store_performance.png"), Inches(0.45), Inches(1.10), width=Inches(8.55))
    add_card(
        s9, 9.15, 1.10, 3.73, 5.82,
        "Store-Level Insights",
        [
            "#1 Hell's Kitchen ($236.5K, 33.8%): Leads Coffee ($91.2K) & Coffee Beans ($18.6K), yet lags Branded merch ($1.9K vs $6.2K at Lower Manhattan).",
            "#2 Astoria ($232.2K, 33.2%): Operates 2 fewer hours/day (7 AM–7 PM) yet leads Tea ($67.8K) & afternoon/evening sales ($15.2K–$16.9K/hr from 12–7 PM).",
            "#3 Lower Manhattan ($230.1K, 32.9%): Highest ATV ($4.81) & basket (1.50 items/tx); huge 6–7 AM commuter surge, then drops to $737 at 7 PM & $299 at 8 PM."
        ],
        accent_color=C_ESPRESSO, title_size=13, body_size=10
    )

    # SLIDE 10: Key Business Insights Matrix
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Synthesized Business Insights Matrix", "Cross-cutting analytical findings backed by verified POS calculations", 10)

    insight_cards = [
        ("1. Growth Driven by Foot Traffic, Not Ticket Size", [
            "Daily revenue doubled from $2,635/day (Jan) to $5,550/day (Jun) while ATV barely moved ($4.65–$4.72).",
            "Implication: Capacity during 8–10 AM rush and ticket-size expansion (items/tx = 1.44) are the next major growth levers."
        ], C_DARK),
        ("2. Operating Hours Misaligned with Neighborhood Demand", [
            "Lower Manhattan earned just $1,036 total after 7 PM across 6 months, whereas Astoria closes at 7:59 PM despite earning $16,944 in its 7 PM hour.",
            "Implication: Reallocating labor hours between locations captures unmet demand without net payroll expansion."
        ], C_CARAMEL),
        ("3. Strong Category Concentration & Merchandising Gaps", [
            "Large Hot Chocolates & Barista Espressos lead SKU revenue; Bakery attach is only ~15% of transactions.",
            "Hell's Kitchen sells 2x the Coffee Beans of Astoria ($18.6K vs $10.2K) but 69% less Branded merch than Lower Manhattan."
        ], C_ESPRESSO),
        ("4. Pricing & Catalog Governance Opportunities", [
            "15 SKUs carry 2–4 different prices (e.g., ~25% pastry surcharges in Lower Manhattan; 4 prices on Organic Decaf Blend).",
            "Bottom 10 packaged retail SKUs tie up shelf space at <1 unit/day chain-wide."
        ], C_GREEN),
    ]
    for i, (t, b, col) in enumerate(insight_cards):
        add_card(s10, 0.45 + (i % 2) * 6.32, 1.15 + (i // 2) * 2.88, 6.10, 2.66, t, b, accent_color=col, title_size=13.5, body_size=10.5)

    # SLIDE 11: Strategic Recommendations & Action Plan
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Strategic Recommendations & Action Plan", "Prioritized operational, merchandising, and pricing actions for Maven Roasters", 11)

    rec_rows = [
        ["P1 (High)", "Rebalance Store Hours & Rush Staffing", "Test closing Lower Manhattan at 7 PM (<$1.1K rev 7–9 PM) & extend Astoria to 6 AM–8 PM ($16.9K at 7 PM); schedule 55%+ staff for 7:30–10:30 AM.", "Lower evening waste + capture Astoria shoulder demand"],
        ["P2 (High)", "Morning Pastry Combos & Size Upsells", "Prompt POS morning Coffee+Bakery bundles (raise attach from ~15%) and +$0.50–$0.75 Rg->Lg upsells on Tea/Drip.", "Lift Items/Tx (1.44 -> 1.60+) & boost ATV ($4.69 -> $5.00+)"],
        ["P3 (Med)", "Hell's Kitchen Branded Merch Reset", "Co-locate mugs/tumblers beside Hell's Kitchen's top-performing whole-bean display; test Bean+Mug bundle.", "Close $4.3K/6mo Branded merch gap vs Lower Manhattan"],
        ["P4 (Med)", "POS Price Book & Catalog Cleanup", "Audit 15 multi-price SKUs (standardize Lower Manhattan pastry tiers) and fix raw spelling variants.", "Clean margin governance & consistent customer pricing"],
        ["P5 (Low)", "Retail Bundle / Rationalize Slow SKUs", "Bundle Bottom-10 Packaged Chocolate & Loose Tea into gift sets or trim SKUs moving <1 unit/day.", "Higher retail shelf turnover & lower dead stock"],
    ]
    add_styled_table(
        s11, 0.45, 1.15, 12.43, 5.72,
        ["Priority", "Initiative", "Concrete Action", "Expected Top-Line / Operational Impact"],
        rec_rows,
        col_widths=[1.15, 2.75, 5.25, 3.28]
    )

    # SLIDE 12: Portfolio Deliverables & Future Roadmap
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Deliverables Summary & Analytics Roadmap", "Production-ready BI assets delivered and next-phase data enhancements", 12)

    add_card(
        s12, 0.45, 1.15, 6.05, 5.75,
        "Delivered Project Artifacts",
        [
            "Power BI Project (.pbip) & Template (.pbit) with 4 report pages, Drill-Through page, Report Page Tooltip, Bookmarks & Custom Theme.",
            "7 Modular Power Query (.pq) scripts + Cleaned Star Schema Excel & CSVs (data/cleaned/).",
            "34-Measure DAX Catalog (powerbi/dax/all_measures.dax) in dedicated _Measures table.",
            "Full Technical & Business Docs (docs/*.md) + GitHub-ready README.md.",
            "5 Verified 1920x1080 Visuals + Automated QA Reconciliation Script (scripts/05_qa_verify.py)."
        ],
        accent_color=C_DARK, title_size=14, body_size=10.5
    )
    add_card(
        s12, 6.83, 1.15, 6.05, 5.75,
        "Future Analytics Roadmap (Phase 2)",
        [
            "Ingest Unit Cost (COGS) & Store Labor/Rent tables to unlock true Gross Margin % and Store Profitability analysis.",
            "Add POS Receipt Header ID (multi-line order grouping) to enable Market Basket / Affinity analysis (e.g., Coffee + Croissant lift).",
            "Integrate Loyalty / Customer IDs to measure repeat visit frequency, cohort retention, and churn.",
            "Connect daily NYC weather & local event feeds to refine morning staffing forecasts."
        ],
        accent_color=C_CARAMEL, title_size=14, body_size=10.5
    )

    prs.save(str(OUT_PPTX))
    print(f"Saved 12-slide presentation to {OUT_PPTX}")


if __name__ == "__main__":
    main()
