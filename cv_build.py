"""Build Khaled_Abdul-Aal_CV.pdf.

Run from this folder:  python3 cv_build.py
Requires reportlab. Edit the CONTENT block below to change the CV.
"""

import os
# The sandbox sets SOURCE_DATE_EPOCH, which makes ReportLab stamp the PDF with that
# fixed date (it showed 1 January 2022). Drop it so the file carries its build date.
os.environ.pop("SOURCE_DATE_EPOCH", None)

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Table, TableStyle, HRFlowable, KeepTogether)

OUT = "Khaled_Abdul-Aal_CV.pdf"

LINK = colors.HexColor("#255594")
RULE = colors.HexColor("#888888")
INK = colors.HexColor("#000000")

MARGIN_L = 46.8
MARGIN_R = 47.5
MARGIN_T = 35.7
MARGIN_B = 36.0
CONTENT_W = A4[0] - MARGIN_L - MARGIN_R

# --------------------------------------------------------------------------- content
NAME = "Khaled Abdul-Aal Saied"
ROLE = "Data Analyst"
CONTACT = ('khaldbdalal370@gmail.com | +20 112 009 3894 | Beni Suef, Egypt | '
           '<link href="https://www.linkedin.com/in/khaled-abdul-aal-b20762246/" color="#255594">LinkedIn</link> | '
           '<link href="https://www.kaggle.com/khaledabdulaal" color="#255594">Kaggle</link> | '
           '<link href="https://khaledabdulaal.github.io/" color="#255594">khaledabdulaal.github.io</link> |')
CONTACT2 = ('<link href="https://github.com/KhaledAbdulAal" color="#255594">'
            'github.com/KhaledAbdulAal</link>')

PROFILE = (
    "Data Analyst with hands-on experience in data cleaning, analysis, visualization and dashboard "
    "development using Excel, Power BI, Python and SQL. Built end-to-end data analysis projects that turn "
    "raw data into insights for decision-making. Currently a Data Analysis Instructor, delivering practical "
    "training and real-world projects."
)

SKILLS = (
    "Excel (Power Query, Power Pivot, XLOOKUP, LET, INDIRECT, OFFSET, SUMPRODUCT) | "
    "Python (Pandas, NumPy, Matplotlib, Seaborn) | Power BI (Power Query, DAX, Star Schema) | SQL | Git | "
    "GitHub | Statistics | Data Cleaning | Feature Engineering | Data Modeling | Data Visualization | "
    "Dashboard Development | Machine Learning (Classification, Regression, Clustering) | Web Scraping"
)

EXPERIENCE = [
    ("Data Analysis Instructor, Data Route Academy", "May 2025 - Present", [
        "Delivered practical training in data analysis using Excel, Python, SQL and Power BI.",
        "Designed and teach a 24-lecture Data Analysis diploma and a 24-hour Excel course covering Excel, "
        "Python, SQL, Power BI and Statistics.",
        "Designed hands-on exercises, assignments and real-world projects that simulate Data Analyst tasks "
        "and workflows.",
        "Taught data cleaning, analysis, visualization and dashboard development with industry-relevant tools.",
        "Gave continuous feedback to help learners apply analytical concepts to real business problems.",
    ]),
    ("Freelance Data Analyst, Khamsat and Mostaql", "October 2024 - Present", [
        "Delivered data analysis work for clients on the Khamsat and Mostaql freelance platforms "
        "since October 2024.",
        "Khamsat profile at level 2 with 13 clients and 10 ratings; Mostaql profile with one completed "
        "project rated 5.0.",
        "Typical work: cleaning and validating raw data, building Excel reports and dashboards, and "
        "answering specific business questions with the results.",
    ]),
]

TRAINING = [
    ("Trainee, Accumed", "October 2026 - December 2026", [
        "Two-month training placement at Accumed.",
    ]),
]

SITE_REPO = ("https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io/tree/main/Projects/"
             "Excel/NileTech%20Retail%202024-2025%20%E2%80%94%20Commercial%20Profitability%20%26%20"
             "Operations%20Control%20Tower")
EG_REPO = ("https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io/tree/main/Projects/Excel/"
           "E-commerce%20Sales%20Analysis%20%E2%80%94%20Egyptian%20Retail%20Market%20(2025)")
MAZAJ_REPO = ("https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io/tree/main/Projects/PowerBI/"
              "Mazaj%20Restaurant%20Sales%20Analysis%20%E2%80%94%206%20Branches%2C%20150k%20Orders%20"
              "(2022-2024)")
OLIST_REPO = ("https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io/tree/main/Projects/Python/"
             "Olist%20E-Commerce%20Performance%20Analysis%20%E2%80%94%2099%2C441%20Orders%20(2016-2018)")
HOTEL_REPO = ("https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io/tree/main/Projects/Python/"
              "Hotel%20Booking%20Demand%20Analysis%20%E2%80%94%20119%2C390%20Bookings%20(2015-2017)")
DATACO_REPO = ("https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io/tree/main/Projects/PowerBI/"
               "Supply%20Chain%20%26%20Logistics%20Analytics%20%E2%80%94%20DataCo%2C%20180k%20Line%20"
               "Items%20(2015-2018)")

PROJECTS = [
    ("NileTech Retail 2024-2025: Commercial Profitability &amp; Operations Dashboard | Microsoft Excel", [
        "Audited 4,245 raw retail transactions down to 4,200 unique orders and logged every fix in a "
        "5-column cleaning audit trail (duplicates, text and date inconsistencies, blanks kept unbiased). "
        "Revenue counted on completed orders only.",
        "Built a 7-sheet star-schema workbook (sales fact table, product and branch dimensions) with an "
        "INDEX/MATCH enrichment layer and a SUMIFS/COUNTIFS/AVERAGEIFS engine driving an interactive "
        "dashboard (4 dropdown filters, 5 charts).",
        "Found net revenue of 73.02M EGP (+13.70% YoY) but gross margin down 56 bps to 18.22%, with 34.17% "
        "of orders lost to cancellations and returns. B2B margin ran 6.7 pp below B2C (15.61% vs 22.30%) on "
        "11.35% average discounts. Recommended a 7-8% discount cap and a quality audit of Audio (22.76% "
        "returns) and the Assiut branch (41.57% order leakage).",
        "Tools: Microsoft Excel, Structured Tables, INDEX/MATCH, SUMIFS, Data Cleaning, Dashboard Design, "
        "Business Insights.",
    ], "github.com/KhaledAbdulAal/KhaledAbdulAal.github.io", SITE_REPO),

    ("EG-SALES: E-commerce Sales &amp; Profitability Analysis, Egyptian Retail Market (2025) | Microsoft Excel", [
        "Analyzed a simulated dataset of ~6,000 Egyptian e-commerce orders (5,028 delivered) to find why "
        "profit growth lagged behind revenue, ahead of promotional budget allocation. Net revenue 4.72M EGP "
        "at a 25.5% profit margin.",
        "Cleaned and validated the data, resolving 23 data quality issues (duplicates, nulls, wrong date "
        "types, pricing anomalies, outliers, text inconsistencies).",
        "Built an interactive executive dashboard (filters by payment method, channel, order date). Found "
        "the highest return rates in Assiut (23.5%), Beni Suef (20.4%) and Minya (20.3%), in Fashion "
        "(24.98%), and on Cash on Delivery orders (19.5% vs 11-13% prepaid).",
        "Showed the 30% discount tier turned margin negative (-3.34%), with 116 loss-making orders across "
        "the 20-30% tiers. Recommended capping discounts at 20% and shifting spend to high-margin products "
        "(34-36%) and Home Appliances (29.95%).",
        "Tools: Microsoft Excel, PivotTables, PivotCharts, XLOOKUP, Slicers &amp; Timelines, Data Cleaning, "
        "PowerPoint.",
    ], "github.com/KhaledAbdulAal/KhaledAbdulAal.github.io", EG_REPO),

    ("Olist E-Commerce Performance Analysis, Brazilian Marketplace (2016-2018) | Python", [
        "Analyzed 99,441 orders across 9 related tables in Python, from schema verification and a data "
        "quality audit through exploratory analysis, five hypothesis tests and customer segmentation.",
        "Showed that joining orders, items and payments before aggregating inflates payment value by 26.86% "
        "(R$ 4.30M), then pre-aggregated to order grain for a R$ 0.00 reconciliation against the raw totals.",
        "Tested five business hypotheses with non-parametric methods and effect sizes: late delivery lowers "
        "the mean review score from 4.29 to 2.57 (Cohen's d = 1.45), and regional order-value gaps come from "
        "freight rather than product spend.",
        "Segmented 93,358 delivered customers with RFM scoring validated by K-Means (k=4, silhouette 0.395), "
        "since 97% of buyers order only once, and found 21,888 potential loyalists worth R$ 5.17M.",
        "Recommended a 48-hour dispatch SLA in late-prone regions (Rio de Janeiro, Nordeste) and Day-14/45 "
        "retention triggers.",
        "Tools: Python, Pandas, NumPy, SciPy, scikit-learn, Matplotlib, Seaborn, Plotly, Jupyter.",
    ], "github.com/KhaledAbdulAal/KhaledAbdulAal.github.io", OLIST_REPO),

    ("Hotel Booking Demand Analysis: 119,390 Bookings at Two Portuguese Hotels (2015-2017) | Python", [
        "Analyzed 119,390 bookings from July 2015 to August 2017 at a Lisbon city hotel and an Algarve "
        "resort in Python, from a data quality audit through exploratory analysis across eight business "
        "areas and five SciPy hypothesis tests.",
        "Found that only 60.85% of EUR 42.71M in booked room value converts into recognised revenue, with "
        "EUR 16.72M lost to cancellations: the 14,586 Non Refund group blocks cancel at 99.36%, and "
        "bookings made more than 90 days out cancel at 44.74%-67.65%.",
        "Tools: Python, Pandas, NumPy, SciPy, Matplotlib, Plotly, Hypothesis Testing, Jupyter.",
    ], "github.com/KhaledAbdulAal/KhaledAbdulAal.github.io", HOTEL_REPO),

    ("Phone Prices Analysis | Python", [
        "End-to-end preprocessing and exploratory analysis of a phone prices dataset in Python. Handled "
        "missing values and outliers, engineered new features and applied statistical methods to find the "
        "key factors that influence price.",
        "Delivered visualizations showing patterns and correlations across device specifications and price "
        "segments.",
        "Tools: Python, Pandas, NumPy, Matplotlib, Seaborn.",
    ], None, None),

    ("Restaurant Chain Sales Analysis | Power BI &amp; SQL", [
        "Analyzed 150,000 orders across 6 branches in Cairo, Alexandria and Mansoura between 2022 and 2024 in Power BI. Prepared data in Power Query, replacing "
        "placeholder product names with real names via M Language mapping and adding surrogate IDs for key "
        "dimensions.",
        "Transformed a flat table into a Star Schema: one Fact table and 6 Dimension tables, including a "
        "custom Date Dimension built in DAX.",
        "Built DAX measures for Revenue, Profit Margin, Average Order Value and MoM Growth.",
        "Delivered an interactive dashboard covering branch performance, category and channel analysis, "
        "sales trends and customer demographics.",
        "Tools: Power BI, Power Query, DAX, M Language, Excel.",
    ], "github.com/KhaledAbdulAal/KhaledAbdulAal.github.io", MAZAJ_REPO),

    ("Amazon Sales Analysis | Microsoft Excel", [
        "Analyzed a 50,000-order Amazon sales dataset in Excel. Cleaned the data: handled missing values, "
        "removed duplicates, standardized data types and fixed inconsistencies across key columns.",
        "Built Pivot Tables across categories, payment methods, discount levels and time periods.",
        "Found revenue trends across 2022-2023, top categories by quantity sold (Beauty, Fashion, Books), "
        "seasonal patterns by month and payment method distribution. KPIs: Total Revenue ($32.8M), Average "
        "Rating (3.0), Total Quantity Sold (149,970).",
        "Tools: Microsoft Excel, Pivot Tables, Data Cleaning, Data Analysis.",
    ], None, None),

    ("Supply Chain &amp; Logistics Analytics, DataCo (2015-2018) | Power BI", [
        "End-to-end Power BI case study on the DataCo supply chain dataset: 180,519 line items modeled into a "
        "Kimball star schema with 57 DAX measures, delivered as a five-page dashboard.",
        "Analyzed $33.05M net sales across 65,752 orders.",
    ], "github.com/KhaledAbdulAal/KhaledAbdulAal.github.io", DATACO_REPO),
]

EDUCATION = ("Bachelor of Computer Science, Faculty of Computer Science and Artificial Intelligence, "
             "Beni Suef, Egypt | 2020 - 2024")
LANGUAGES = "Arabic (Native) | English (Intermediate, 3/5)"

# --------------------------------------------------------------------------- styles
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=8.5, leading=10.8, textColor=INK,
                      alignment=TA_JUSTIFY, spaceAfter=0)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.6, leading=10.4, textColor=INK,
                    spaceBefore=6.0, spaceAfter=0)
JOB = ParagraphStyle("job", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=INK)
DATE = ParagraphStyle("date", fontName="Helvetica-Oblique", fontSize=8.5, leading=11, textColor=INK,
                      alignment=TA_RIGHT)
PROJ = ParagraphStyle("proj", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=INK,
                      spaceBefore=2.0, spaceAfter=0.0)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=10.5, bulletIndent=1.0, bulletFontName="Helvetica",
                     bulletFontSize=8.5, spaceAfter=1.0)


def section(title):
    return [Paragraph(title.upper(), H2),
            HRFlowable(width="100%", thickness=0.7, color=RULE, spaceBefore=0.2, spaceAfter=3.1)]


def bullets(items):
    return [Paragraph(t, BUL, bulletText="\u2022") for t in items]


def project_block(title, items, repo_text, repo_url):
    flow = [Paragraph(title, PROJ)]
    flow += bullets(items)
    if repo_text:
        flow.append(Paragraph('Repository: <link href="%s" color="#255594">%s</link>'
                              % (repo_url, repo_text), BUL, bulletText="\u2022"))
    return [KeepTogether(flow)]


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=MARGIN_L, rightMargin=MARGIN_R,
                          topMargin=MARGIN_T, bottomMargin=MARGIN_B,
                          title="Khaled Abdul-Aal Saied - CV", author="Khaled Abdul-Aal Saied")
    frame = Frame(MARGIN_L, MARGIN_B, CONTENT_W, A4[1] - MARGIN_T - MARGIN_B,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="main")
    doc.addPageTemplates([PageTemplate(id="cv", frames=[frame])])

    name = ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=19, leading=23.1,
                          alignment=TA_CENTER, textColor=INK, spaceAfter=0.0)
    role = ParagraphStyle("role", fontName="Helvetica-Bold", fontSize=11, leading=13,
                          alignment=TA_CENTER, textColor=INK, spaceAfter=0.4)
    contact = ParagraphStyle("contact", fontName="Helvetica", fontSize=8, leading=10.4,
                             alignment=TA_CENTER, textColor=colors.HexColor("#3d3d3d"))

    story = [Paragraph(NAME, name), Paragraph(ROLE, role),
             Paragraph(CONTACT, contact), Paragraph(CONTACT2, contact),
             HRFlowable(width="100%", thickness=0.7, color=RULE, spaceBefore=6.45, spaceAfter=0.7)]

    story += section("Profile")
    story.append(Paragraph(PROFILE, BODY))

    story += section("Skills")
    story.append(Paragraph(SKILLS, BODY))

    story += section("Professional Experience")
    for i, (title, dates, items) in enumerate(EXPERIENCE):
        t = Table([[Paragraph(title, JOB), Paragraph(dates, DATE)]],
                  colWidths=[CONTENT_W * 0.75, CONTENT_W * 0.25])
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 3.0 if i else 0.0),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 0.9),
                               ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(t)
        story += bullets(items)

    story += section("Training")
    for i, (title, dates, items) in enumerate(TRAINING):
        t = Table([[Paragraph(title, JOB), Paragraph(dates, DATE)]],
                  colWidths=[CONTENT_W * 0.75, CONTENT_W * 0.25])
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0.0),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 0.9),
                               ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(t)
        story += bullets(items)

    story += section("Projects")
    for title, items, repo_text, repo_url in PROJECTS:
        story += project_block(title, items, repo_text, repo_url)

    story += section("Education")
    story.append(Paragraph(EDUCATION, BODY))

    story += section("Languages")
    story.append(Paragraph(LANGUAGES, BODY))

    doc.build(story)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
