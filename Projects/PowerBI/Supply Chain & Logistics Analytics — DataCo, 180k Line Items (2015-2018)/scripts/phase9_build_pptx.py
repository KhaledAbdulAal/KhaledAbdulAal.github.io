"""
Phase 9: Build 14-Slide Executive PowerPoint Report (.pptx)
===========================================================
Generates presentation/Supply_Chain_Analytics_Executive_Report.pptx
using exact verified KPIs, editable corporate layouts, native tables,
dashboard renders, Star Schema ERD, and standalone RCA charts.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
SHOTS_DIR = PROJECT_ROOT / "screenshots"
CHARTS_DIR = PROJECT_ROOT / "presentation" / "charts"
OUT_PPTX = PROJECT_ROOT / "presentation" / "Supply_Chain_Analytics_Executive_Report.pptx"
OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)

# Corporate Palette
NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY_MID = RGBColor(0x1E, 0x29, 0x3B)
BLUE = RGBColor(0x25, 0x63, 0xEB)
SKY = RGBColor(0x0E, 0xA5, 0xE9)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
RED = RGBColor(0xEF, 0x44, 0x44)
INDIGO = RGBColor(0x63, 0x66, 0xF1)
BG = RGBColor(0xF1, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)
TEXT = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
SLATE = RGBColor(0x64, 0x74, 0x8B)
LIGHT_BLUE = RGBColor(0xEB, 0xF2, 0xFF)
LIGHT_RED = RGBColor(0xFE, 0xF2, 0xF2)
LIGHT_GREEN = RGBColor(0xEC, 0xFD, 0xF5)
LIGHT_AMBER = RGBColor(0xFF, 0xFB, 0xEB)

FONT_NAME = "Segoe UI"


def set_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=WHITE, border_color=None, border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if rounded:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    return shp


def add_text(slide, x, y, w, h, text, size=11, bold=False, italic=False, color=TEXT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(1)
    tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=10.5, color=TEXT, space_after=6):
    """items = list of (bold_prefix, body_text) tuples."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    for i, (prefix, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r0 = p.add_run()
        r0.text = "▸ "
        r0.font.name = FONT_NAME
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = BLUE
        if prefix:
            r1 = p.add_run()
            r1.text = prefix + " "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = TEXT
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_NAME
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb


def add_chrome(slide, title, subtitle, slide_num, total_slides=14, section_tag=""):
    set_bg(slide, BG)
    # Top navy header bar
    add_rect(slide, 0, 0, 13.333, 0.92, fill_color=NAVY)
    add_rect(slide, 0, 0.92, 13.333, 0.04, fill_color=BLUE)
    if section_tag:
        add_text(slide, 0.50, 0.10, 8.5, 0.20, section_tag.upper(), size=8, bold=True, color=SKY)
    add_text(slide, 0.50, 0.27, 11.8, 0.36, title, size=18.5, bold=True, color=WHITE)
    add_text(slide, 0.50, 0.62, 11.8, 0.24, subtitle, size=9.5, color=RGBColor(0xCB, 0xD5, 0xE1))
    # Footer
    add_rect(slide, 0, 7.12, 13.333, 0.38, fill_color=WHITE, border_color=BORDER, border_pt=0.5)
    add_text(slide, 0.50, 7.19, 9.5, 0.22,
             "DataCo Smart Supply Chain Analytics  •  Power BI | Power Query | DAX  •  Verified Data (2015–2018)",
             size=8, color=SLATE)
    add_text(slide, 11.50, 7.19, 1.35, 0.22, f"{slide_num} / {total_slides}", size=8.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, label, value, sub, accent=BLUE, sub_color=MUTED):
    add_rect(slide, x, y, w, h, fill_color=WHITE, border_color=BORDER, border_pt=1.0, rounded=True)
    add_rect(slide, x + 0.02, y + 0.14, 0.07, h - 0.28, fill_color=accent)
    add_text(slide, x + 0.18, y + 0.12, w - 0.26, 0.20, label.upper(), size=8, bold=True, color=SLATE)
    add_text(slide, x + 0.18, y + 0.33, w - 0.26, 0.44, value, size=22, bold=True, color=TEXT)
    add_text(slide, x + 0.18, y + h - 0.30, w - 0.26, 0.22, sub, size=8.3, color=sub_color)


def add_styled_table(slide, x, y, w, h, headers, rows, col_widths=None, font_size=8.8, header_color=NAVY):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    # Header row
    for c, htxt in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    # Data rows
    for r_idx, row in enumerate(rows, start=1):
        bg_c = WHITE if r_idx % 2 == 1 else RGBColor(0xF8, 0xFA, 0xFC)
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.bold = (c == 0)
            r.font.color.rgb = RED if ("-$" in str(val) or "100.0%" in str(val) or "15.79%" in str(val)) else TEXT
    return tbl_shape


def add_picture_fit(slide, img_path, x, y, max_w, max_h):
    """Place image centered inside bounding box without distortion."""
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    pw, ph = iw * ratio, ih * ratio
    px = x + (max_w - pw) / 2
    py = y + (max_h - ph) / 2
    return slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: COVER
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    add_rect(s1, 0, 0, 0.22, 7.5, fill_color=BLUE)
    add_rect(s1, 9.60, 0, 3.733, 7.5, fill_color=NAVY_MID)
    # Decorative geometric accent bars
    add_rect(s1, 9.95, 1.35, 2.90, 0.08, fill_color=SKY)
    add_rect(s1, 9.95, 2.45, 2.15, 0.08, fill_color=BLUE)
    add_rect(s1, 9.95, 3.55, 2.55, 0.08, fill_color=EMERALD)
    add_text(s1, 9.95, 1.55, 2.9, 0.70, "$33.05M", size=30, bold=True, color=WHITE)
    add_text(s1, 9.95, 2.05, 2.9, 0.30, "NET SALES ANALYZED", size=9.5, bold=True, color=SKY)
    add_text(s1, 9.95, 2.65, 2.9, 0.70, "65,752", size=30, bold=True, color=WHITE)
    add_text(s1, 9.95, 3.15, 2.9, 0.30, "UNIQUE GLOBAL ORDERS", size=9.5, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_text(s1, 9.95, 3.75, 2.9, 0.70, "57.31%", size=30, bold=True, color=RED)
    add_text(s1, 9.95, 4.25, 2.9, 0.30, "VALID ORDERS LATE (SLA GAP)", size=9.5, bold=True, color=EMERALD)
    add_text(s1, 9.95, 5.15, 2.9, 1.20,
             "• 180,519 Line Items\n• 20,652 Customers\n• 118 Products | 164 Countries\n• 2015-01 to 2018-01",
             size=10.5, color=RGBColor(0xCB, 0xD5, 0xE1))

    add_text(s1, 0.85, 1.75, 8.2, 0.35, "EXECUTIVE BUSINESS INTELLIGENCE REPORT", size=11, bold=True, color=SKY)
    add_text(s1, 0.85, 2.20, 8.3, 1.50, "Supply Chain &\nLogistics Analytics", size=42, bold=True, color=WHITE)
    add_rect(s1, 0.85, 3.92, 1.80, 0.08, fill_color=BLUE)
    add_text(s1, 0.85, 4.18, 8.1, 0.75,
             "Business Intelligence & Operational Performance Analysis\nRoot Cause Investigation  •  DataCo Smart Supply Chain Dataset",
             size=15, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_text(s1, 0.85, 5.75, 8.1, 0.45,
             "Tools & Architecture:   Power BI (.pbip / TMDL)   •   Power Query (M)   •   DAX   •   Python EDA & ML",
             size=11, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
    add_text(s1, 0.85, 6.40, 8.1, 0.30, "Portfolio Case Study  |  Senior Data Analyst Engagement", size=10, color=SLATE)

    # ------------------------------------------------------------------
    # SLIDE 2: EXECUTIVE SUMMARY
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "SLA Mismatches & TRANSFER Fraud Drive the Biggest Operational Risks",
               "End-to-end diagnostic across $33.05M Net Sales, 65,752 global orders, and 3 years of fulfillment history",
               2, section_tag="Executive Summary")

    add_kpi_card(s2, 0.50, 1.25, 2.95, 1.15, "Net Sales (Revenue)", "$33.05M", "Gross $36.78M  •  10.14% discount", BLUE)
    add_kpi_card(s2, 3.63, 1.25, 2.95, 1.15, "Total Profit & Margin", "$3.97M", "12.00% Net Margin (stable YoY)", EMERALD)
    add_kpi_card(s2, 6.76, 1.25, 2.95, 1.15, "Late Delivery Rate", "57.31%", "36,048 of 62,897 valid orders late", RED, RED)
    add_kpi_card(s2, 9.89, 1.25, 2.95, 1.15, "Cancel / Fraud Exposure", "$1.41M", "2,855 orders — 100% TRANSFER", AMBER, AMBER)

    add_rect(s2, 0.50, 2.68, 6.00, 4.12, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s2, 0.72, 2.84, 5.55, 0.30, "Engagement Context & Analytical Objectives", size=12, bold=True, color=NAVY)
    add_bullets(s2, 0.72, 3.22, 5.55, 3.40, [
        ("Business Mandate:", "Move beyond descriptive dashboards to diagnose late deliveries, margin leaks, product profitability, and customer/regional dynamics."),
        ("Methodology:", "10-phase BI pipeline: audit -> clean -> Star Schema -> 57 validated DAX measures -> ML root-cause -> 5-page Power BI blueprint."),
        ("Grain Governance:", "Reconciled item-level financials ($0.00 diff) vs. order-level shipping metrics to eliminate multi-item double counting."),
        ("Key Data Limits:", "No freight/shipping-cost column; sequential market-wave recording; Oct 2017 basket-size regime shift; mislabeled catalog tags."),
    ], size=10.5, space_after=11)

    add_rect(s2, 6.75, 2.68, 6.09, 4.12, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s2, 6.97, 2.84, 5.65, 0.30, "Top 4 Headline Discoveries", size=12, bold=True, color=NAVY)
    cards = [
        ("1. Systemic SLA Mismatch (Not Regional)", "Shipping Mode drives 83.97% of late-delivery variance. First Class is 100% late (2.00d actual vs 1d SLA). Recalibrating SLAs cuts late rate 57.31% → 34.26%.", LIGHT_RED, RED),
        ("2. 100% of Fraud/Cancel = TRANSFER", "All 2,855 canceled/suspected-fraud orders ($1.41M sales, $160.5K profit) come from TRANSFER payments (15.79% failure rate vs 0.00% other modes).", LIGHT_AMBER, AMBER),
        ("3. Healthy 12.0% Margin, Hidden Erosion", "High discounts (21–25%) trim margin -144 bps vs 0% discount. Only 3 SKUs lose money net (-$1,391), yet 18.71% of items post negative profit.", LIGHT_BLUE, BLUE),
        ("4. Fragmented Base, Revenue ≠ Profit", "56.98% repeat buyers across 20,652 customers. #1 customer Mary Smith ($9.4K sales) generated -$866 net profit — segmenting on profit matters.", LIGHT_GREEN, EMERALD),
    ]
    cy = 3.24
    for title_c, body_c, bg_c, acc in cards:
        add_rect(s2, 6.97, cy, 5.65, 0.80, fill_color=bg_c, border_color=BORDER, border_pt=0.6, rounded=True)
        add_rect(s2, 6.99, cy + 0.10, 0.06, 0.60, fill_color=acc)
        add_text(s2, 7.16, cy + 0.08, 5.38, 0.22, title_c, size=9.2, bold=True, color=NAVY)
        add_text(s2, 7.16, cy + 0.30, 5.38, 0.45, body_c, size=8.0, color=MUTED)
        cy += 0.88

    # ------------------------------------------------------------------
    # SLIDE 3: BUSINESS PROBLEM
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "Six Core Supply Chain Challenges Framed as Testable Business Questions",
               "Translating management pain points into measurable KPIs and root-cause hypotheses",
               3, section_tag="Business Problem")

    probs = [
        ("Chronic Late Deliveries", "57.31% of valid orders miss SLA; $18.08M revenue tied to late shipments.", "Is the root cause regional capacity, seasonality, or unrealistic SLA targets?", RED),
        ("Unverified Shipping Costs", "Management suspects high logistics costs — but no freight column exists.", "Document data gap & measure SLA variance, delay days, and margin proxies.", AMBER),
        ("Mode Performance Gaps", "First, Second, Same Day, and Standard Class show wildly unequal delivery reliability.", "Which shipping modes systematically fail promised timelines?", BLUE),
        ("Regional Margin Variance", "Global regions operate across 5 markets & 164 countries with uneven profitability.", "Which regions underperform on margin vs. revenue — accounting for data waves?", SKY),
        ("Loss-Making Products", "33,784 line items (18.71%) carry negative profit (-$3.88M gross loss).", "Are losses concentrated in specific SKUs, discount tiers, or data artifacts?", INDIGO),
        ("Customer & Fraud Risk", "2,855 orders canceled or flagged for suspected fraud ($1.41M exposure).", "Which segments drive retention, and where do cancellations concentrate?", EMERALD),
    ]
    pxs = [0.50, 4.71, 8.92]
    pys = [1.35, 4.18]
    for idx_p, (ptitle, pstake, pq, pcol) in enumerate(probs):
        x = pxs[idx_p % 3]
        y = pys[idx_p // 3]
        add_rect(s3, x, y, 3.92, 2.52, fill_color=WHITE, border_color=BORDER, rounded=True)
        add_rect(s3, x, y, 3.92, 0.10, fill_color=pcol)
        add_text(s3, x + 0.22, y + 0.25, 3.5, 0.30, f"0{idx_p+1}  •  {ptitle}", size=11.5, bold=True, color=NAVY)
        add_text(s3, x + 0.22, y + 0.65, 3.48, 0.20, "BUSINESS STAKES", size=7.8, bold=True, color=SLATE)
        add_text(s3, x + 0.22, y + 0.85, 3.48, 0.65, pstake, size=9.6, color=MUTED)
        add_rect(s3, x + 0.22, y + 1.56, 3.48, 0.74, fill_color=BG, rounded=True)
        add_text(s3, x + 0.34, y + 1.63, 3.24, 0.18, "KEY ANALYTICAL QUESTION", size=7.2, bold=True, color=pcol)
        add_text(s3, x + 0.34, y + 1.82, 3.24, 0.42, pq, size=8.6, italic=True, color=TEXT)

    # ------------------------------------------------------------------
    # SLIDE 4: DATASET OVERVIEW
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "180,519 Line Items Span 3 Years, 65,752 Orders & 164 Countries",
               "Source: Kaggle DataCo Smart Supply Chain Dataset (DataCoSupplyChainDataset.csv, Windows-1252 / Latin-1)",
               4, section_tag="Dataset Overview")

    add_styled_table(s4, 0.50, 1.28, 7.60, 4.05,
        ["Entity / Metric", "Verified Value", "Grain / Notes"],
        [
            ["Raw File Dimensions", "180,519 rows × 53 cols", "0 exact duplicate rows; 95.9 MB CSV"],
            ["Primary Fact Grain", "1 Row = 1 Order Line Item", "PK: Order Item Id (180,519 unique)"],
            ["Unique Orders", "65,752 orders", "Avg 2.75 items/order (Valid: 62,897)"],
            ["Date Coverage", "2015-01-01 to 2018-01-31", "Ship dates: 2015-01-03 to 2018-02-06"],
            ["Customers", "20,652 unique", "Billing states: US & Puerto Rico"],
            ["Products / Categories", "118 SKUs / 51 Category IDs", "11 Depts ('Electronics' split across 2 IDs)"],
            ["Geography", "5 Markets / 23 Regions", "164 Countries (translated Spanish → EN)"],
            ["Financial Totals", "$33.05M Net Sales", "Gross $36.78M | Profit $3.97M | 12.00%"],
            ["Auxiliary Clickstream", "tokenized_access_logs.csv", "Separate web logs (not joined to orders)"],
        ],
        col_widths=[2.25, 2.25, 3.10], font_size=8.8
    )

    add_rect(s4, 8.38, 1.28, 4.46, 5.45, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_rect(s4, 8.38, 1.28, 4.46, 0.42, fill_color=RED)
    add_text(s4, 8.58, 1.38, 4.06, 0.24, "CRITICAL DATA LIMITATIONS", size=10, bold=True, color=WHITE)
    add_bullets(s4, 8.58, 1.85, 4.06, 4.70, [
        ("No Shipping Cost:", "Neither CSV includes freight fees or carrier costs. Logistics efficiency uses SLA variance & delay days — never invented cost proxies."),
        ("Sequential Market Waves:", "Markets appear in rotating multi-quarter waves (e.g., 2015 Q1 = LATAM only; 2016 Q1 = Pacific Asia only). Regional YoY shifts are recording artifacts."),
        ("Oct 2017 Regime Shift:", "Order basket size drops abruptly from ~3.0 to 1.00 item/order from Oct 2017 onward (Pacific Asia & Europe only)."),
        ("Mislabeled Catalog Tags:", "e.g., 'Field & Stream Fire Safe' sits under Fishing; 'SOLE E25 Elliptical' under Basketball."),
        ("Noisy Lat / Lon Coords:", "Store coordinates span illogical bounds (PR in Seattle); destination maps use Order Country instead."),
    ], size=9.2, space_after=10)

    add_rect(s4, 0.50, 5.55, 7.60, 1.18, fill_color=LIGHT_BLUE, border_color=BLUE, border_pt=0.8, rounded=True)
    add_text(s4, 0.72, 5.68, 7.15, 0.24, "DOUBLE-COUNTING GUARDRAIL (DUAL-GRAIN DESIGN)", size=9.2, bold=True, color=BLUE)
    add_text(s4, 0.72, 5.95, 7.15, 0.65,
             "Financial columns ('Order Profit Per Order', 'Order Item Total') are actually ITEM-level — safe to sum directly.\nOperational columns ('Late_delivery_risk', 'Days for shipping', 'Shipping Mode') repeat identically per Order Id — MUST be aggregated at DISTINCT Order Id grain in DAX to avoid inflating totals by 2.75×!",
             size=8.8, color=TEXT)

    # ------------------------------------------------------------------
    # SLIDE 5: DATA PREPARATION
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "Zero-Loss Cleaning Pipeline Reconciles to $0.000000 Variance",
               "Reproducible Python (phase2_clean_data.py) + matching Power Query M script (01_DataCo_Cleaning.pq)",
               5, section_tag="Data Preparation & Power Query")

    add_styled_table(s5, 0.50, 1.28, 12.33, 3.85,
        ["Cleaning Step", "Issue Found in Raw Data", "Action Taken", "Business Impact / Audit Proof"],
        [
            ["Encoding Standardization", "Spanish accents in latin1 CSV", "Read Windows-1252; export UTF-8 BOM", "Eliminates mojibake across 43+ countries"],
            ["Drop 6 Exact Duplicates", "Benefit, Sales/cust, Order Cust Id, etc.", "Removed 6 duplicate columns", "Verified 0.00 max abs diff on 180,519 rows"],
            ["Drop 6 Empty/Sparse Cols", "Product Desc (100% null), PII, Order Zip", "Dropped 6 non-analytical columns", "Order Zipcode 86.24% null; Email/Pwd masked"],
            ["Fix 3 Shifted Customers", "IDs 14577, 17171, 14046 (zip in State)", "Realigned Zip, State, City; Street='Unknown'", "0 invalid states; all ZIPs 5-digit text"],
            ["Missing Last Names", "8 rows with null Customer Lname", "Imputed '' & trimmed Full Name", "100% row retention; no 'Null' artifacts"],
            ["Whitespace Cleanup", "17,925 region; 3,036 street; 1,774 prod.", "Trim + collapse repeated spaces", "Fixes 'South of  USA ' & 'As Seen on  TV!'"],
            ["Country & Category Map", "164 Spanish countries; 2× 'Electronics'", "Mapped 164/164 EN; split Display Name", "Accurate Bing/Azure maps & unique categories"],
            ["Analytical Flags (No Drops)", "33,784 neg-profit; 7,754 canceled items", "Flagged Is Valid/Shipped/Profitable", "Transparent analysis of losses & fraud"],
        ],
        col_widths=[2.35, 3.15, 3.40, 3.43], font_size=8.6
    )

    add_kpi_card(s5, 0.50, 5.42, 2.95, 1.25, "Row Retention", "100.0%", "180,519 / 180,519 rows kept", EMERALD, EMERALD)
    add_kpi_card(s5, 3.63, 5.42, 2.95, 1.25, "Financial Variance", "$0.0000", "Exact match: Sales, Disc, Profit", BLUE)
    add_kpi_card(s5, 6.76, 5.42, 2.95, 1.25, "Null Values Remaining", "0", "Across all 49 cleaned columns", SKY)
    add_kpi_card(s5, 9.89, 5.42, 2.95, 1.25, "Country Translation", "164 / 164", "0 unmapped • 0 collisions", INDIGO)

    # ------------------------------------------------------------------
    # SLIDE 6: DATA MODEL (STAR SCHEMA)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "Single-Direction Kimball Star Schema Powers Fast, Ambiguity-Free DAX",
               "6 normalized CSV tables + dedicated _Measures table (57 curated DAX measures in TMDL format)",
               6, section_tag="Data Modeling")

    add_rect(s6, 0.45, 1.18, 9.15, 5.72, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s6, SHOTS_DIR / "Data_Model_Diagram.png", 0.52, 1.25, 9.01, 5.58)

    add_rect(s6, 9.80, 1.18, 3.08, 5.72, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s6, 9.98, 1.36, 2.72, 0.28, "Modeling Best Practices", size=11.5, bold=True, color=NAVY)
    add_bullets(s6, 9.98, 1.72, 2.72, 4.95, [
        ("Fact Grain:", "1 row per Order Item Id (180,519 rows). Compact integer surrogate keys minimize VertiPaq footprint."),
        ("Role-Playing Date:", "DimDate (2015–2018 full years) active on Order Date; inactive on Shipping Date via USERELATIONSHIP."),
        ("No Bidirectional Joins:", "Strictly 1:M single-direction filtering eliminates ambiguity and accelerates slicer performance."),
        ("Denormalized Product:", "Category & Department sit inside DimProduct (118 rows) — zero unnecessary snowflaking."),
        ("Report Hygiene:", "All FKs, sort keys, and raw numeric columns hidden so users consume validated DAX measures only."),
        ("Integrity Verified:", "0 orphan keys across all 6 relationships; 100% PK uniqueness."),
    ], size=8.6, space_after=8)

    # ------------------------------------------------------------------
    # SLIDE 7: EXECUTIVE PERFORMANCE ANALYSIS
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "Margin Held Steady at 12.0%; 2017 Sales Dip Driven by Oct–Dec Regime Shift",
               "Page 1 Dashboard Render  •  $33.05M Net Sales | $3.97M Profit | 65,752 Orders",
               7, section_tag="Executive Performance")

    add_rect(s7, 0.45, 1.16, 9.25, 5.76, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s7, SHOTS_DIR / "Executive_Overview.png", 0.52, 1.24, 9.11, 5.60)

    add_rect(s7, 9.88, 1.16, 3.00, 5.76, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s7, 10.05, 1.32, 2.66, 0.28, "Annual Performance", size=11, bold=True, color=NAVY)
    add_styled_table(s7, 10.02, 1.68, 2.72, 2.05,
        ["Year", "Net Sales", "Profit", "YoY"],
        [
            ["2015", "$11.09M", "$1.32M", "Base"],
            ["2016", "$11.06M", "$1.31M", "-0.3%"],
            ["2017*", "$10.61M", "$1.30M", "-4.0%"],
            ["2018†", "$0.30M", "$0.03M", "Jan only"],
        ],
        col_widths=[0.62, 0.78, 0.68, 0.64], font_size=7.8
    )
    add_text(s7, 10.05, 3.88, 2.66, 0.25, "Key Trend Insights", size=10.5, bold=True, color=NAVY)
    add_bullets(s7, 10.05, 4.18, 2.66, 2.55, [
        ("Flat Profit Resilience:", "Despite -4.03% Net Sales in 2017, Profit fell only -0.46% ($1.304M vs $1.310M)."),
        ("*Oct 2017 Shift:", "Basket size fell from ~3.0 to 1.0 item/order starting Oct 2017."),
        ("†Partial 2018:", "Only January 2018 (Pacific Asia) is present — never compare to full years."),
        ("Margin Stability:", "Monthly margin stayed steady near 12.0% with no structural collapse."),
    ], size=8.4, space_after=8)

    # ------------------------------------------------------------------
    # SLIDE 8: SHIPPING & LOGISTICS ANALYSIS
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "First Class Fails SLA 100% of the Time; Second Class Fails 80%",
               "Page 2 Dashboard Render  •  Valid Order Grain (n = 62,897)  •  No freight cost column in source",
               8, section_tag="Shipping & Logistics")

    add_rect(s8, 0.45, 1.16, 9.25, 5.76, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s8, SHOTS_DIR / "Shipping_Performance.png", 0.52, 1.24, 9.11, 5.60)

    add_rect(s8, 9.88, 1.16, 3.00, 5.76, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s8, 10.05, 1.32, 2.66, 0.28, "SLA Gap by Mode", size=11, bold=True, color=NAVY)
    add_styled_table(s8, 10.02, 1.68, 2.72, 2.10,
        ["Mode", "SLA", "Actual", "Late %"],
        [
            ["Same Day", "0.0d", "0.48d", "48.4%"],
            ["First Class", "1.0d", "2.00d", "100.0%"],
            ["Second Class", "2.0d", "4.00d", "80.0%"],
            ["Standard", "4.0d", "3.99d", "39.8%"],
        ],
        col_widths=[0.90, 0.52, 0.62, 0.68], font_size=7.8
    )
    add_text(s8, 10.05, 3.92, 2.66, 0.25, "Operational Bottlenecks", size=10.5, bold=True, color=NAVY)
    add_bullets(s8, 10.05, 4.22, 2.66, 2.55, [
        ("Zero Variability (FC):", "All 9,602 First Class valid orders ship in exactly 2 days vs. 1-day promise."),
        ("Uniform Across Regions:", "Every major region mirrors the exact same mode failure heatmap."),
        ("3-Year Flat Line:", "Late rate never deviated materially from 57% between 2015 and 2018."),
        ("Margin Impact:", "Late vs on-time margin t-test is NOT significant (p = 0.126); churn cost is unobserved."),
    ], size=8.4, space_after=8)

    # ------------------------------------------------------------------
    # SLIDE 9: PRODUCT & PROFITABILITY ANALYSIS
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "Top 9 SKUs Anchor Sales; Discounts Above 15% Erode Margin by -144 bps",
               "Page 3 Dashboard Render  •  118 SKUs | 51 Unique Categories | 3 Net Loss-Making SKUs",
               9, section_tag="Product & Profitability")

    add_rect(s9, 0.45, 1.16, 9.25, 5.76, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s9, SHOTS_DIR / "Product_Analysis.png", 0.52, 1.24, 9.11, 5.60)

    add_rect(s9, 9.88, 1.16, 3.00, 5.76, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s9, 10.05, 1.32, 2.66, 0.28, "Profitability Takeaways", size=11, bold=True, color=NAVY)
    add_bullets(s9, 10.05, 1.68, 2.66, 4.95, [
        ("Extreme Concentration:", "Field & Stream 16 Gun Fire Safe alone = $6.23M (18.84% of revenue) and $756K profit."),
        ("3 Net Loss SKUs:", "SOLE E35 (-$965), Bushnell Rangefinder (-$256), SOLE E25 (-$170) — 36 high-ticket items total."),
        ("Item-Level Volatility:", "33,784 items (18.71%) post negative profit (-$3.88M gross loss) spread across SKUs."),
        ("Discount Erosion:", "0% discount earns 13.09% margin vs. 11.65% at 21–25% (-144 bps). High discounts (16%+) account for $785K of item losses."),
        ("Taxonomy Alert:", "Source system mislabels categories (Fire Safe → 'Fishing'; Rip Deck → 'Cleats'). Clean master data before category budgeting."),
    ], size=8.5, space_after=9)

    # ------------------------------------------------------------------
    # SLIDE 10: CUSTOMER & REGIONAL ANALYSIS
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "Consumer Segment Leads (51.9%); All 5 Markets Share 56.5%–57.7% Late Rates",
               "Pages 4 & 5 Combined View  •  20,652 Customers  •  23 Order Regions  •  Sequential Market-Wave Caveat",
               10, section_tag="Customer & Regional Analysis")

    add_rect(s10, 0.45, 1.18, 6.12, 3.82, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s10, 0.62, 1.26, 5.75, 0.22, "Page 4: Customer Analytics", size=9.2, bold=True, color=BLUE)
    add_picture_fit(s10, SHOTS_DIR / "Customer_Analysis.png", 0.52, 1.50, 5.98, 3.42)

    add_rect(s10, 6.76, 1.18, 6.12, 3.82, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s10, 6.93, 1.26, 5.75, 0.22, "Page 5: Regional Performance", size=9.2, bold=True, color=EMERALD)
    add_picture_fit(s10, SHOTS_DIR / "Regional_Analysis.png", 6.83, 1.50, 5.98, 3.42)

    # Key metrics strip bottom
    add_rect(s10, 0.45, 5.18, 6.12, 1.72, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s10, 0.65, 5.29, 5.70, 0.24, "Customer Insights", size=10.5, bold=True, color=NAVY)
    add_bullets(s10, 0.65, 5.56, 5.70, 1.22, [
        ("Segments:", "Consumer 51.9% ($17.16M) | Corporate 30.3% ($10.03M) | Home Office 17.7% ($5.86M); AOV ~$498–$505."),
        ("Retention:", "56.98% repeat buyers (11,768); 43.02% one-time buyers (8,884 retention target)."),
        ("Profit Trap:", "#1 customer Mary Smith ($9,437 sales) posted -$866 net profit (-9.2% margin)."),
    ], size=8.4, space_after=4)

    add_rect(s10, 6.76, 5.18, 6.12, 1.72, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_text(s10, 6.96, 5.29, 5.70, 0.24, "Regional Insights & Wave Caveat", size=10.5, bold=True, color=NAVY)
    add_bullets(s10, 6.96, 5.56, 5.70, 1.22, [
        ("Revenue Leaders:", "Europe $9.77M (29.6%), LATAM $9.24M (27.9%), Pacific Asia $7.43M (22.5%)."),
        ("Margin Watch:", "Lowest-margin regions are all Pacific Asia: E. Asia (11.0%), Oceania (11.1%), W. Asia (11.3%)."),
        ("Critical Caveat:", "Markets appear in sequential quarter waves — compare margins/rates, NOT quarter volume."),
    ], size=8.4, space_after=4)

    # ------------------------------------------------------------------
    # SLIDE 11: ROOT CAUSE ANALYSIS
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "Two Structural Root Causes Explain Delays and 100% of Order Failures",
               "Statistical attribution modeling (Random Forest + Logistic Regression) & payment-rail audit",
               11, section_tag="Root Cause Analysis")

    add_rect(s11, 0.45, 1.18, 6.18, 4.00, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s11, CHARTS_DIR / "rca_feature_importance.png", 0.54, 1.26, 6.00, 3.84)

    add_rect(s11, 6.80, 1.18, 6.08, 4.00, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s11, CHARTS_DIR / "payment_fraud_breakdown.png", 6.89, 1.26, 5.90, 3.84)

    add_rect(s11, 0.45, 5.36, 6.18, 1.54, fill_color=LIGHT_RED, border_color=RED, border_pt=0.8, rounded=True)
    add_text(s11, 0.65, 5.47, 5.80, 0.22, "ROOT CAUSE #1: SHIPPING MODE SLA MISMATCH (83.97%)", size=9.2, bold=True, color=RED)
    add_text(s11, 0.65, 5.72, 5.80, 1.05,
             "• Logistic AUC with Shipping Mode ALONE = 0.7402 vs. 0.7434 with all 11 features (+0.0031 gain).\n• Geography adds almost zero explanatory power (Market 0.27%, Region 1.20%).\n• Order Hour is #2 (7.79%): 06:00 orders are 52.7% late vs. 62.3% at 12:00 noon (+9.55 pp swing) — likely dispatch cutoff bottleneck.",
             size=8.6, color=TEXT)

    add_rect(s11, 6.80, 5.36, 6.08, 1.54, fill_color=LIGHT_AMBER, border_color=AMBER, border_pt=0.8, rounded=True)
    add_text(s11, 7.00, 5.47, 5.70, 0.22, "ROOT CAUSE #2: TRANSFER PAYMENT RAIL (100%)", size=9.2, bold=True, color=RGBColor(0xB4, 0x53, 0x09))
    add_text(s11, 7.00, 5.72, 5.70, 1.05,
             "• 100.0% of all canceled (1,367) and suspected-fraud (1,488) orders use TRANSFER payments.\n• TRANSFER suffers a 15.79% combined failure/fraud rate (8.23% fraud + 7.56% cancel).\n• CASH, DEBIT, and PAYMENT have 0.00% cancellations and 0.00% fraud flags.",
             size=8.6, color=TEXT)

    # ------------------------------------------------------------------
    # SLIDE 12: KEY BUSINESS INSIGHTS (FACTS VS HYPOTHESES)
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, "Separating Verified Facts from Hypotheses Requiring Additional Data",
               "Disciplined consulting evidence taxonomy — zero fabricated findings or unsupported claims",
               12, section_tag="Key Business Insights")

    quads = [
        ("OBSERVED FACTS (Directly Measured)", BLUE, LIGHT_BLUE, [
            ("57.31% Late Rate:", "36,048 of 62,897 valid orders miss SLA (+0.57d avg)."),
            ("First Class:", "9,602 / 9,602 (100.0%) ship in 2.00d vs. 1d SLA."),
            ("TRANSFER Risk:", "2,855 / 2,855 canceled & fraud orders ($1.41M sales)."),
            ("3 Net Loss SKUs:", "SOLE E35, E25 & Bushnell Rangefinder net -$1,391."),
            ("Repeat Rate:", "56.98% repeat; Top 20% customers = 49.94% of sales."),
        ]),
        ("ANALYTICAL FINDINGS (Modeled / Tested)", EMERALD, LIGHT_GREEN, [
            ("Mode Dominates:", "83.97% RF importance; +0.0031 AUC beyond mode."),
            ("SLA Simulation:", "FC 1→2d & SC 2→4d drops late rate to 34.26% (-23.05 pp)."),
            ("Margin vs Delay:", "Late vs on-time margin diff NOT significant (p = 0.126)."),
            ("Discount Drag:", "21–25% discounts compress margin -144 bps vs. 0%."),
            ("Regime Shift:", "2017 sales dip reflects Oct–Dec 1-item/order change."),
        ]),
        ("HYPOTHESES (Need External Data)", AMBER, LIGHT_AMBER, [
            ("H1 Expedited Churn:", "Paying extra for 1–2d SLA and waiting 2–4d may elevate churn & CS tickets (no CS logs available)."),
            ("H2 Midday Cutoff:", "12:00 noon late spike (62.3%) may stem from carrier pickup batching (needs WMS timestamps)."),
            ("H3 Freight Leakage:", "Actual carrier costs are unobserved without a freight-cost column."),
            ("H4 Transfer Holds:", "Manual bank settlement delays may trigger cancellations & fraud flags."),
        ]),
        ("DATA QUALITY & GOVERNANCE ALERTS", RED, LIGHT_RED, [
            ("No Freight Cost:", "Add actual order-level shipping fees to calculate landed profit."),
            ("Catalog Taxonomy:", "Fix mislabeled categories (e.g., Fire Safe under 'Fishing')."),
            ("Profit Ratio Noise:", "64,495 rows show slight source rounding mismatch vs. Net Sales × Ratio; always compute margins from dollar sums."),
            ("Market Waves:", "Avoid raw QoQ/YoY regional volume claims without normalizing active quarters."),
        ]),
    ]
    qpos = [(0.50, 1.25), (6.76, 1.25), (0.50, 4.18), (6.76, 4.18)]
    for (qtitle, qcol, qbg, qitems), (qx, qy) in zip(quads, qpos):
        add_rect(s12, qx, qy, 6.08, 2.72, fill_color=WHITE, border_color=BORDER, rounded=True)
        add_rect(s12, qx, qy, 6.08, 0.40, fill_color=qcol)
        add_text(s12, qx + 0.18, qy + 0.08, 5.72, 0.24, qtitle, size=9.5, bold=True, color=WHITE)
        add_bullets(s12, qx + 0.18, qy + 0.50, 5.72, 2.12, qitems, size=8.6, space_after=5)

    # ------------------------------------------------------------------
    # SLIDE 13: BUSINESS RECOMMENDATIONS
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, "Prioritized Action Roadmap: Quick Wins First, Strategic Growth Second",
               "Grounded impact targets tied directly to verified operational and financial evidence",
               13, section_tag="Business Recommendations")

    add_styled_table(s13, 0.50, 1.22, 7.25, 5.55,
        ["Pri.", "Initiative / Action", "Quantified Basis", "Owner / Timing"],
        [
            ["P1", "Recalibrate First Class (1→2d) & Second Class (2→4d) SLAs + audit 12:00 cutoff", "Eliminates 14,497 false-alarm late orders (57.3% → 34.3%)", "Ops VP\n0–30 days"],
            ["P1", "Add real-time fraud scoring & verification on TRANSFER payments; nudge to DEBIT", "Targets 100% of cancel/fraud risk (2,855 orders / $1.41M)", "Payments\n0–60 days"],
            ["P2", "Cap discounts >15% & review pricing on SOLE E35, E25 & Bushnell Rangefinder", "Protects 144 bps margin spread (13.09% vs 11.65%)", "Pricing\n30–90 days"],
            ["P2", "Instrument missing data: freight cost, carrier ID, WMS scans & fix SKU taxonomy", "Unlocks true landed margin & accurate category P&L", "Data Eng\n60–120 days"],
            ["P3", "A/B retention campaign for 8,884 one-time buyers + Pacific Asia margin review", "Illustrative 10% lift ≈ $446K gross order opp.* (test first)", "Growth / GM\n90–180 days"],
        ],
        col_widths=[0.50, 2.75, 2.65, 1.35], font_size=8.4
    )

    add_rect(s13, 7.95, 1.22, 4.90, 4.55, fill_color=WHITE, border_color=BORDER, rounded=True)
    add_picture_fit(s13, CHARTS_DIR / "sla_realignment_bridge.png", 8.03, 1.32, 4.74, 4.35)

    add_rect(s13, 7.95, 5.92, 4.90, 0.85, fill_color=LIGHT_BLUE, border_color=BLUE, border_pt=0.8, rounded=True)
    add_text(s13, 8.12, 6.02, 4.56, 0.65,
             "*Transparency Note: SLA reduction (-23.05 pp) is exact mathematical simulation on historical orders. The ~$446K retention opportunity (888 × $502.71 AOV) is an illustrative planning hypothesis — validate via A/B cohort test before scaling.",
             size=7.6, color=TEXT)

    # ------------------------------------------------------------------
    # SLIDE 14: CONCLUSION & DELIVERABLES
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    set_bg(s14, NAVY)
    add_rect(s14, 0, 0, 13.333, 0.12, fill_color=BLUE)

    add_text(s14, 0.65, 0.48, 12.0, 0.30, "CONCLUSION & EXECUTIVE TAKEAWAYS", size=10, bold=True, color=SKY)
    add_text(s14, 0.65, 0.80, 12.0, 0.55, "Turn Supply Chain Reporting into Operational Decision-Making", size=26, bold=True, color=WHITE)

    takeaways = [
        ("01", "Fix Promises Before Trucks", "84% of late deliveries come from unrealistic First & Second Class SLAs — immediate policy alignment removes 14,497 false breaches.", RED),
        ("02", "Plug the $1.41M Payment Leak", "100% of canceled & suspected-fraud orders flow through TRANSFER payments. Securing one rail protects 4.34% of all orders.", AMBER),
        ("03", "Manage Profit, Not Just Revenue", "Cap >15% promos (-144 bps drag), fix mislabeled categories, and evaluate customers on net margin (not top-line sales alone).", EMERALD),
    ]
    tx = 0.65
    for num, head, body, col in takeaways:
        add_rect(s14, tx, 1.72, 3.80, 2.15, fill_color=NAVY_MID, border_color=RGBColor(0x33, 0x41, 0x55), rounded=True)
        add_rect(s14, tx, 1.72, 3.80, 0.08, fill_color=col)
        add_text(s14, tx + 0.24, 1.96, 1.0, 0.45, num, size=24, bold=True, color=col)
        add_text(s14, tx + 0.24, 2.48, 3.35, 0.35, head, size=13, bold=True, color=WHITE)
        add_text(s14, tx + 0.24, 2.86, 3.35, 0.85, body, size=9.6, color=RGBColor(0xCB, 0xD5, 0xE1))
        tx += 4.10

    add_rect(s14, 0.65, 4.25, 12.00, 2.25, fill_color=NAVY_MID, border_color=RGBColor(0x33, 0x41, 0x55), rounded=True)
    add_text(s14, 0.90, 4.44, 11.5, 0.28, "COMPLETE PORTFOLIO DELIVERABLES INCLUDED IN REPOSITORY", size=9.5, bold=True, color=SKY)
    delivs = [
        ("Cleaned Data & Star Schema:", "DataCo_Cleaned.csv (180,519×49) + 6 normalized Star Schema CSVs + 164-country English map."),
        ("Power BI Project (.pbip / TMDL):", "Full semantic model, Date table, 6 relationships, 57 DAX measures, enterprise JSON theme & 5-page report."),
        ("Documentation & Scripts:", "Data Cleaning, Data Model, DAX Measures & Business Insights docs + reproducible Python/M scripts."),
        ("Visuals & Executive Deck:", "5 data-accurate dashboard renders, Star Schema ERD, 3 RCA charts & this editable 14-slide PPTX."),
    ]
    dx = 0.90
    dy = 4.86
    for i, (dh, db) in enumerate(delivs):
        cx = dx + (i % 2) * 5.85
        cy = dy + (i // 2) * 0.72
        add_text(s14, cx, cy, 5.55, 0.24, f"✓  {dh}", size=10.2, bold=True, color=EMERALD)
        add_text(s14, cx + 0.28, cy + 0.24, 5.30, 0.40, db, size=8.8, color=RGBColor(0xCB, 0xD5, 0xE1))

    add_text(s14, 0.65, 6.82, 12.0, 0.30,
             "Thank You  •  DataCo Smart Supply Chain Analytics  •  Questions & Deep-Dive Available via Interactive Power BI Report",
             size=10, color=SLATE, align=PP_ALIGN.CENTER)

    prs.save(str(OUT_PPTX))
    print(f"Saved 14-slide presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    build_presentation()
