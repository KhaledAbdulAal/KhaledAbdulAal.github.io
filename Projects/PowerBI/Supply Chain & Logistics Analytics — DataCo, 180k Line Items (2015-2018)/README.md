# Supply Chain & Logistics Analytics — End-to-End Power BI Project

[![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%7C%20TMDL-F2C811?logo=powerbi&logoColor=black)](powerbi/Supply_Chain_Analytics.pbip)
[![DAX](https://img.shields.io/badge/DAX-57%20Validated%20Measures-2563EB)](powerbi/DAX/All_Measures.dax)
[![Python](https://img.shields.io/badge/Python-3.10%20EDA%20%26%20ML-3776AB?logo=python&logoColor=white)](scripts/)
[![Presentation](https://img.shields.io/badge/Executive%20Report-14%20Slides%20PPTX-D24726)](presentation/Supply_Chain_Analytics_Executive_Report.pptx)

An enterprise-grade, portfolio-ready **Supply Chain & Logistics Analytics** case study analyzing **$33.05M in Net Sales**, **$3.97M in Profit**, **65,752 global orders**, **20,652 customers**, and **164 destination countries** from the **DataCo Smart Supply Chain** dataset (`2015-01` to `2018-01`).

> Rather than stopping at descriptive dashboards, this project investigates operational bottlenecks, validates dual-grain calculations to `$0.00` variance, isolates root causes with statistical modeling, distinguishes **observed facts from hypotheses**, and translates findings into prioritized executive actions.

---

## 1. Project Overview

| Dimension | Summary |
|---|---|
| **Business Domain** | Global E-Commerce Supply Chain, Fulfillment & Profitability |
| **Time Period** | Order Dates: `2015-01-01` to `2018-01-31` · Ship Dates: `2015-01-03` to `2018-02-06` |
| **Volume** | `180,519` Order Line Items · `65,752` Orders (`62,897` Valid, `2,855` Canceled/Fraud) |
| **Primary Revenue Convention** | `Net Sales` (after promotional discounts); `Valid Orders` for Delivery Rate denominators |
| **Deliverables** | Cleaned Star Schema · Power BI Project (`.pbip` + TMDL + Theme) · 57 DAX Measures · 5 Dashboard Renders · 4 Technical Docs · Editable 14-Slide PowerPoint Executive Report |

---

## 2. Business Problem

Management faces six interconnected supply chain challenges:
1. **Chronic late deliveries** (`57.31%` of valid orders miss scheduled SLA).
2. **Perceived high shipping costs** (no freight-cost column exists in source — documented honestly as a data gap).
3. **Inconsistent delivery reliability** across `Same Day`, `First Class`, `Second Class`, and `Standard Class`.
4. **Regional margin disparities** across 5 global markets and 23 regions.
5. **Negative-profit exposure** (`33,784` line items / `18.71%` lose money; 3 SKUs net negative overall).
6. **Order failures & fraud risk** (`2,855` orders / `$1.41M` Net Sales canceled or flagged as suspected fraud).

---

## 3. Project Objectives

- Establish a **single-source-of-truth Star Schema** with strict reconciliation (`$0.000000` diff) and zero multi-item double counting.
- Answer core executive questions across **Financial Performance**, **Shipping & Delivery**, **Product Profitability**, **Customer Analytics**, and **Regional Operations**.
- Quantify the **true root causes** of late deliveries and order failures using statistical testing and interpretable machine learning.
- Deliver an **actionable, prioritized management roadmap** grounded solely in verified data.

---

## 4. Dataset Description & Source

- **Source:** [DataCo Smart Supply Chain for Big Data Analysis (Kaggle)](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
- **Raw File:** `DataCoSupplyChainDataset.csv` (`180,519` rows × `53` columns, `Windows-1252` / `latin1`, `95.9 MB`)
- **Auxiliary Files:** `DescriptionDataCoSupplyChain.csv` (data dictionary), `tokenized_access_logs.csv` (separate web clickstream logs; not joined to order facts)
- **Note on Redistribution:** Raw CSVs (~95 MB each) and large derived CSVs can be excluded from Git pushes via `.gitignore` — download the raw dataset from the official Kaggle link above and rerun `scripts/phase2_clean_data.py` and `scripts/phase3_build_star_schema.py` to reproduce every table identically.

---

## 5. Tools & Technologies

- **Power BI (`.pbip` / TMDL / PBIR / JSON Theme):** Semantic modeling, Star Schema, 57 DAX measures, 5-page enterprise report blueprint.
- **Power Query (M):** Reproducible encoding, deduplication, address repair, whitespace cleanup, and Spanish→English country standardization (`01_DataCo_Cleaning.pq`, `02_Star_Schema_Queries.pq`).
- **DAX:** `VAR`, `CALCULATE`, `SUMX`, `AVERAGEX`, `SUMMARIZE`, `DIVIDE`, `FILTER`, `ALLSELECTED`, `REMOVEFILTERS`, `TOPN`, `RANKX`, `SWITCH`, `SAMEPERIODLASTYEAR`, `TOTALYTD`, `USERELATIONSHIP`.
- **Python 3.10:** `pandas`, `numpy`, `scipy` (Welch's t-test), `scikit-learn` (Logistic Regression & Random Forest attribution), `matplotlib`, `Pillow`, `python-pptx` (14-slide executive deck).

---

## 6. Data Cleaning Process (Zero Unjustified Row Removal)

Full audit log: [`docs/Data_Cleaning_Documentation.md`](docs/Data_Cleaning_Documentation.md) · Scripts: [`phase2_clean_data.py`](scripts/phase2_clean_data.py) | [`01_DataCo_Cleaning.pq`](powerbi/PowerQuery/01_DataCo_Cleaning.pq)

- **100% Row Retention:** All `180,519` records preserved; negative-profit items (`33,784`) and canceled/fraud orders (`7,754`) are **flagged**, never deleted.
- **Dropped 12 Columns:** 6 exact duplicates (`0.00` diff across all rows), 4 empty/constant/masked PII columns (`Product Description`, `Customer Email`, `Customer Password`, `Product Status`), `Order Zipcode` (86.24% null), and `Product Image`.
- **Repaired 3 Shifted Customer Rows:** `Customer Id` `14577`, `17171`, `14046` (zip codes stored in `Customer State`, `'CA'` in `Customer City`); zero-padded all `Customer Zipcode` values to 5-digit strings.
- **Imputed 8 Missing Last Names** cleanly without introducing `"Null"` labels.
- **Normalized Whitespace** (`Order Region`: 17,925 rows; `Customer Street`: 3,036; `Product Name`: 1,774; `Category Name`: 1,543; `Department Name`: 362).
- **Standardized Geography & Categories:** Mapped `'EE. UU.'` → `'United States'` (`111,146` rows) and **164/164 Spanish `Order Country` names → English**; added `Category Display Name` to separate two distinct `'Electronics'` categories (`13` Footwear vs. `37` Outdoors).
- **Reconciliation Verified:** `Gross Sales` (`$36,784,735.01`), `Discount Amount` (`$3,730,378.40`), `Net Sales` (`$33,054,402.38`), and `Profit` (`$3,966,902.97`) reconcile with **`$0.000000` difference**.

---

## 7. Data Model (Kimball Star Schema)

Full documentation: [`docs/Data_Model_Documentation.md`](docs/Data_Model_Documentation.md)

![Star Schema Data Model](screenshots/Data_Model_Diagram.png)

- **`FactOrders`** (`180,519` rows; grain = 1 row per `Order Item Id`)
- **`DimDate`** (`1,461` rows; contiguous `2015–2018` calendar years; marked as Date table; active on `Order Date`, inactive on `Shipping Date`)
- **`DimCustomer`** (`20,652` rows; PK = `Customer Id`)
- **`DimProduct`** (`118` rows; denormalized Category & Department; PK = `Product Id`)
- **`DimGeography`** (`3,772` rows; surrogate PK = `Geography Key`)
- **`DimShipping`** (`12` rows; surrogate PK = `Shipping Key`)
- **`_Measures`** (dedicated folder container for **57 curated DAX measures**)
- All relationships are **1:M single-direction filtering** with **0 orphan keys** and technical keys hidden from report users.

---

## 8. Key KPIs (Verified Python & DAX)

Full library: [`powerbi/DAX/All_Measures.dax`](powerbi/DAX/All_Measures.dax) · Documentation: [`docs/DAX_Measures_Documentation.md`](docs/DAX_Measures_Documentation.md)

| KPI | Verified Value | Grain / Definition |
|---|---:|---|
| **Net Sales (Primary Revenue)** | **`$33,054,402.38`** | Item-level (`Gross Sales - Discount`) |
| **Gross Sales / Discounts** | `$36,784,735.01` / `$3,730,378.40` | `10.14%` weighted discount rate |
| **Total Profit / Margin %** | **`$3,966,902.97`** / **`12.00%`** | `18.71%` of line items lose money (`-$3.88M`) |
| **Total Orders (Valid / Canceled+Fraud)** | **`65,752`** (`62,897` / `2,855`) | `4.34%` canceled/suspected fraud (`$1.41M` sales) |
| **Average Order Value / Profit per Order** | `$502.71` / `$60.33` | Order-level |
| **Late Delivery Rate % (Valid Orders)** | **`57.31%`** (`36,048` orders) | Order-level (`All Orders` ref: `54.82%`) |
| **On-Time / Early Delivery Rate %** | **`42.69%`** (`26,849` orders) | `15,127` advance + `11,722` exact on-time |
| **Avg Actual / Scheduled Shipping Days** | `3.50 d` / `2.94 d` (`+0.57 d` delay) | Order-level valid orders |
| **SLA-Realigned Simulated Late Rate** | **`34.26%`** (`21,551` orders) | If First Class SLA = 2d & Second Class SLA = 4d |
| **Total Customers / Repeat Rate** | `20,652` / **`56.98%`** | `11,768` repeat (2+ orders); `3.18` orders/customer |

---

## 9. Dashboard Pages & Screenshots

> **Note:** Compiled binary `.pbix` files require Power BI Desktop's local VertiPaq engine. This repo provides the complete Microsoft **Power BI Project (`.pbip` + TMDL + Theme)** in [`powerbi/`](powerbi/) with a 3-step [`PowerBI_Setup_Guide.md`](powerbi/PowerBI_Setup_Guide.md). The PNGs below are **data-accurate visual renders** matching the Power BI layout and exact validated numbers 1:1.

### Page 1: Executive Overview
![Executive Overview](screenshots/Executive_Overview.png)

### Page 2: Shipping & Logistics Performance
![Shipping Performance](screenshots/Shipping_Performance.png)

### Page 3: Product & Profitability Analysis
![Product Analysis](screenshots/Product_Analysis.png)

### Page 4: Customer Analytics
![Customer Analytics](screenshots/Customer_Analysis.png)

### Page 5: Regional Performance
![Regional Analysis](screenshots/Regional_Analysis.png)

---

## 10. Key Findings (Full Analysis: [`Business_Insights.md`](docs/Business_Insights.md))

1. **Systemic SLA Mismatch Drives 84% of Late Deliveries:** Logistic Regression using `Shipping Mode` *alone* achieves `AUC = 0.7402` (vs. `0.7434` with all 11 features). Random Forest attributes **`83.97%`** importance to `Shipping Mode`, **`7.79%`** to `Order Hour` (`52.7%` late at 06:00 vs. `62.3%` at 12:00), and only **`0.27%`** to `Market`. **`First Class` fails SLA 100.00% of the time** (9,602/9,602 orders arrive in exactly 2.00d vs. 1d SLA).
2. **100% of Canceled & Suspected Fraud Orders Use `TRANSFER`:** All **2,855** canceled (`1,367`) and suspected-fraud (`1,488`) orders (`$1.41M` Net Sales / `$160.5K` Profit) originate in `TRANSFER` payments (`15.79%` combined failure rate vs. `0.00%` in `CASH`, `DEBIT`, and `PAYMENT`).
3. **Stable Margin; 2017 Dip Is a Regime Shift:** Full-year Net Sales moved `$11.09M` (2015) → `$11.06M` (2016) → `$10.61M` (2017, `-4.03%`), while Profit dipped only `-0.46%` (`$1.30M`). The 2017 sales drop reflects an abrupt **October 2017 drop in basket size** from `~3.0` to `1.00` item/order.
4. **Discount Erosion & Loss-Making SKUs:** Only **3 SKUs** net negative overall (`SOLE E35 Elliptical` `-$965.12`, `Bushnell Pro X7 Rangefinder` `-$255.95`, `SOLE E25 Elliptical` `-$169.56`), yet **33,784 items (`18.71%`)** lose money. Discounts of `21–25%` earn **`11.65%`** margin vs. **`13.09%`** at `0%` (`-144 bps`).
5. **Late Deliveries Show No Direct Margin Penalty in This Table:** Welch's t-test (`t = -1.531, p = 0.1259`) finds no statistically significant gross margin gap between late and on-time orders; downstream churn/CS costs are unobserved.
6. **Revenue ≠ Customer Profitability:** `#1` customer `Mary Smith` (`Corporate`, 13 orders, `$9,436.61` Net Sales) generated **`-$866.38` net profit (`-9.2%` margin)**.

---

## 11. Prioritized Business Recommendations

| Priority | Action | Grounded Evidence / Target | Horizon |
|---|---|---|---|
| **P1** | Recalibrate `First Class` (`1→2d`) & `Second Class` (`2→4d`) SLAs + audit `12:00` dispatch cutoff | Eliminates **14,497 false-alarm late orders** (`57.31% → 34.26%`) | 0–30 days |
| **P1** | Add real-time verification & risk controls on `TRANSFER` payments; incentivize `DEBIT` | Targets **100% of cancel/fraud risk** (`2,855` orders / `$1.41M` sales) | 0–60 days |
| **P2** | Cap >15% discounts & audit `SOLE E35`, `SOLE E25`, `Bushnell Rangefinder` pricing | Protects **~144 bps** margin gap (`0%` vs `21–25%` tiers) | 30–90 days |
| **P2** | Instrument missing freight costs, carrier IDs, WMS scans & clean product taxonomy | Unlocks landed-margin P&L & accurate category reporting | 60–120 days |
| **P3** | Run A/B retention campaign on `8,884` one-time buyers & review Pacific Asia margins | *Hypothesis:* 10% lift ≈ `~$446K` gross order opportunity (test first) | 90–180 days |

---

## 12. Repository Structure

```text
Supply-Chain-Logistics-Analytics/
├── data/
│   ├── Country_Name_Mapping.csv       # 164-row Spanish -> English lookup
│   ├── Cleaned/DataCo_Cleaned.csv     # 180,519 x 49 cleaned staging CSV (gitignored if >50MB)
│   ├── StarSchema/                    # FactOrders + 5 Dim tables
│   └── EDA/                           # 21 verified analytical summary CSVs
├── powerbi/
│   ├── Supply_Chain_Analytics.pbip    # Open directly in Power BI Desktop
│   ├── Supply_Chain_Analytics.SemanticModel/  # TMDL Star Schema + 57 DAX measures
│   ├── Supply_Chain_Analytics.Report/         # 5-page PBIR + Enterprise Theme
│   ├── PowerQuery/                    # 01_DataCo_Cleaning.pq & 02_Star_Schema_Queries.pq
│   ├── DAX/All_Measures.dax
│   ├── SupplyChainEnterpriseTheme.json
│   └── PowerBI_Setup_Guide.md
├── docs/
│   ├── Data_Cleaning_Documentation.md
│   ├── Data_Model_Documentation.md
│   ├── DAX_Measures_Documentation.md
│   ├── Business_Insights.md
│   ├── dax_validation_results.json
│   └── eda_rca_summary.json
├── presentation/
│   ├── Supply_Chain_Analytics_Executive_Report.pptx  # Editable 14-slide deck
│   └── charts/                        # 3 standalone RCA charts
├── screenshots/                       # 5 dashboard renders + Star Schema ERD
├── scripts/                           # Fully reproducible Python pipeline (Phases 2–9)
└── README.md
```

---

## 13. Project Limitations

1. **No Freight / Shipping Cost Data:** True landed profitability and cost-per-shipment cannot be calculated from the source CSVs.
2. **Sequential Market-Wave Recording:** Markets appear in rotating multi-quarter waves (see heatmap on Page 5); raw QoQ/YoY regional volume swings must not be read as market exits.
3. **Oct 2017 – Jan 2018 Regime Shift:** Order basket depth abruptly changes from `~3.0` to `1.00` item/order; `2018` includes January only (Pacific Asia).
4. **Mislabeled Catalog Taxonomy & Noisy Coordinates:** SKUs such as `Field & Stream 16 Gun Fire Safe` are tagged under `Fishing`, and `Store Latitude/Longitude` values contain geographic noise (destination maps use `Order Country`).
5. **No Customer Support / Return / Clickstream Join Key:** Downstream costs of late delivery (churn, refunds, tickets) remain unobserved hypotheses.

---

## 14. Future Improvements

- Integrate real **freight/carrier invoices**, **warehouse scan timestamps** (pick/pack/ship), and **return/refund logs** to compute true order-level landed margin and SLA root causes.
- Add **RFM customer clustering** and **churn propensity modeling** once full multi-year overlapping market cohorts exist.
- Connect Power BI Service scheduled refresh + **Row-Level Security (RLS)** by `Market` / `Order Region`.
- Add interactive **Decomposition Tree**, **Field Parameters** (metric switcher), and **live Power BI Desktop screenshots** after saving `Supply_Chain_Analytics.pbix`.
