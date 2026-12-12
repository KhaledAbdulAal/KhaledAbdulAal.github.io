# NileTech Retail (2024–2025): Commercial Profitability & Operations Control Tower

![Excel](https://img.shields.io/badge/Microsoft_Excel-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white)
![Domain](https://img.shields.io/badge/Domain-Retail_%26_Commercial_Analytics-1B365D?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-0D9488?style=for-the-badge)

## 1. Executive Summary & Business Problem
**NileTech Retail** is a multi-channel Egyptian consumer electronics retailer operating across 8 physical and digital branches in Greater Cairo, Alexandria & Delta, Upper Egypt, and E-Commerce. Between 2024 and 2025, topline net revenue expanded **+13.70% YoY**, yet blended gross margin compressed by **-56 bps** and **34.17% of all placed orders (`1,435` of `4,200`) failed to realize revenue** due to cancellations and returns.

This end-to-end Microsoft Excel analytics project audits and cleans **4,245 raw transactional records** down to **4,200 unique orders**, builds a normalized 7-sheet star-schema analytical workbook, and delivers an interactive **Executive Control Tower Dashboard** linking commercial diagnostics directly to margin-recovery and regional turnaround initiatives.

---

## 2. Executive Dashboard Preview

![Dashboard Preview](assets/screenshots/dashboard_preview.png)

> **Interactive Workbook:** Download [`dashboard/NileTech_Retail_2024_2025_Actionable_Dashboard.xlsx`](dashboard/NileTech_Retail_2024_2025_Actionable_Dashboard.xlsx) and open in Microsoft Excel Desktop to slice KPIs and diagnostic tables dynamically using the 4 dashboard dropdown controls (`Year`, `Region`, `Customer_Segment`, `Channel_Type`).

### Executive Presentation Deck
A 12-slide business report built from the same workbook: the business question, the audit trail behind the 4,200 orders, the three headline numbers (`+13.70%` net revenue, `-56 bps` blended margin, `34.17%` order leakage), then the pricing, category and regional diagnostics and the three prioritised actions in order of value.

- [`reports/NileTech_Retail_2024-2025_Report.pptx`](reports/NileTech_Retail_2024-2025_Report.pptx) — editable PowerPoint
- [`reports/NileTech_Retail_2024-2025_Report.pdf`](reports/NileTech_Retail_2024-2025_Report.pdf) — PDF copy for quick reading

---

## 3. Headline KPIs (2024–2025 Realized Performance)

| Metric | 2024–2025 Performance | Commercial Context |
| :--- | :---: | :--- |
| **Total Realized Net Revenue** | **73.02M EGP** | Grew **+13.70% YoY** (`34.17M` -> `38.85M` EGP) across `2,765` completed orders |
| **Total Realized Gross Profit** | **13.49M EGP** | **18.48% Blended GM** (`18.77%` in 2024 -> `18.22%` in 2025, `-56 bps`) |
| **B2B vs. B2C Margin Gap** | **-6.70 pp (-670 bps)** | Corporate B2B (`15.61%` GM) vs. Individual B2C (`22.30%` GM) |
| **Overall Order Leakage Rate** | **34.17%** | `1,435` lost orders (`689` Cancelled `16.40%` + `746` Returned `17.76%`) |
| **Highest Return Category** | **Audio (22.76%)** | `42.54%` total leakage; **Computers** leads volume (`159` returns) |
| **Upper Egypt Return Anomaly** | **20.22%** | `+246 bps` above company avg; `BR-06 Assiut` hits **41.57% total leakage** |

---

## 4. Workbook Architecture & Cleaning Audit

### 7-Sheet Star-Schema Design
1. **`Dashboard`** — Executive banner, 4 interactive dropdown controls (`Year`, `Region`, `Segment`, `Channel`), 6 cell-linked KPI cards, 5 native charts, and action footer.
2. **`Insights_&_Recommendations`** — 1:1 decision matrix mapping Charts 1–5 to quantitative evidence, root cause/risk, and prioritized action items.
3. **`Data Analysis`** — Formula-driven aggregation engine (`SUMIFS`, `COUNTIFS`, `AVERAGEIFS`, `CORREL`) supporting dynamic dashboard slicing across 8 analytical tables.
4. **`Cleaning_Log`** — Full 5-column data quality audit trail documenting every remediation and financial guardrail.
5. **`Sales_Transactions` (`tblSales`)** — 4,200 cleaned & enriched fact rows (`A:AD`) using `INDEX/MATCH`, guarded revenue recognition, and locale-safe Time Intelligence.
6. **`Products_Master` (`tblProducts`)** — 15 SKU records with `Unit_Cost_EGP`, `Unit_Price_EGP`, and standard margin formulas.
7. **`Branches_Master` (`tblBranches`)** — 8 branch/channel records mapped across 4 regions and 3 channel types.

### Key Data Quality & Analytical Guardrails Applied
- **Deduplication:** Enforced unique `Order_ID` grain (`4,245` raw -> `4,200` unique orders).
- **Whitespace & Casing Normalization:** Consolidated `33` `"Credit Card "` and `19` `"CASH"` rows into clean `Credit Card` and `Cash` buckets while explicitly retaining `35` `"Unknown"` rows for audit integrity.
- **ISO Date Enforcement:** Normalized mixed `Order_Date` and `Ship_Date` formats to true Excel dates (`yyyy-mm-dd`) plus locale-independent English month labels (`[$-en-US]mmm`) and numeric `Month_Num`.
- **Completed-Only Revenue Recognition:** Gated `Net_Revenue`, `COGS`, and `Gross_Profit` strictly to `Order_Status = "Completed"` so `1,435` Cancelled/Returned orders never inflate realized financials.
- **Unbiased Customer Satisfaction Scoring:** Preserved `1,189` structural blanks in `Customer_Rating` (including 100% of `689` cancelled orders) rather than zero-filling, maintaining true average satisfaction (**3.80 / 5.00** vs. biased `2.73`).

---

## 5. Key Findings & Strategic Recommendations

| Chart | Strategic Lever | Quantitative Evidence | Concrete Commercial / Operational Action |
| :---: | :--- | :--- | :--- |
| **1** | **Peak Seasonality & BTS Recovery** | **Nov–Dec generated 29.5%** of 2025 revenue (`11.47M` EGP), while **Sep Back-to-School dropped -32.8% YoY** (`5.57M` -> `3.74M` EGP). | Lock in pre-booked B2B/Educational BTS bundles by July; pre-position Q4 inventory 6 weeks ahead of White Friday. |
| **2** | **B2B Pricing Governance** | **Corporate (B2B)** accounts for **53.3% of revenue (`38.88M` EGP)** at just **15.61% GM** due to **11.35% avg discounts** (`2.9x` B2C's `3.97%`). | Cap standard rep discounts at **7–8%**, require Director sign-off `>10%`, and tie rebates to quarterly volume/accessory bundles (`+580K–780K` EGP/yr GP). |
| **3** | **Category Return Reduction** | **Audio (`22.76%` return, `42.54%` leakage)** and **Tablets (`21.60%`)** top failure rates; **Computers (`159` returns)** leads volume exposure. | Audit OEM vendor defect batches and mandate pre-shipment QA & compatibility checklists to reclaim `~1.5M+` EGP/yr. |
| **4** | **Upper Egypt & Payment Mix** | **Upper Egypt** posts **20.22% returns** & **38.90% leakage** (`BR-06 Assiut` `41.57%`). **Instapay/E-Wallet** has lowest leakage (`32.08%` vs. Cash `35.08%`). | Execute a 90-day turnaround audit in `BR-06 Assiut` & `BR-07 Beni Suef`; incentivize Instapay checkout to lower COD return friction. |
| **5** | **Omnichannel SLA Replication** | Lead time shows near-zero correlation with rating (`r = +0.01`). **Online (`BR-08`)** leads satisfaction (**3.87**) & lowest returns (**17.09%**), beating Flagship Stores (**18.22%**). | Replicate Online's confirmation & spec-verification flow inside physical stores and trigger 5-day SLA escalations to eliminate `7+ day` outliers (`18.85%` returns). |

---

## 6. Repository Structure

```text
NileTech_Retail_2024_2025/
├── README.md
├── .gitignore
├── assets/
│   └── screenshots/
│       └── dashboard_preview.png
├── dashboard/
│   └── NileTech_Retail_2024_2025_Actionable_Dashboard.xlsx
├── data/
│   └── NileTech_Retail_2024_2025_Raw_Dataset.xlsx
├── docs/
│   └── Data_Dictionary.md
└── reports/
    ├── NileTech_Retail_2024-2025_Report.pptx
    └── NileTech_Retail_2024-2025_Report.pdf
```

---

## 7. Technical Skills Demonstrated
- **Data Cleaning & Audit Engineering:** Deduplication, `TRIM`/`CLEAN` text normalization, ISO date conversion, missing-value bias prevention, and audit logging.
- **Relational Modeling & Formulas:** Structured Excel Tables (`tblSales`, `tblProducts`, `tblBranches`), `INDEX/MATCH`, dynamic multi-criteria `SUMIFS` / `COUNTIFS` / `AVERAGEIFS`, `CORREL`, and locale-safe Time Intelligence.
- **Executive BI & Visualization:** Control Tower grid layout, dynamic dropdown filtering, conditional formatting heat scales, and synchronized native Excel combo/stacked charts.
