# Maven Roasters — Coffee Shop Sales Analysis & Business Intelligence Dashboard

An end-to-end **Power BI, Power Query, DAX, Star Schema Data Modeling, and Business Storytelling** portfolio project analyzing **`149,116` point-of-sale transactions (`$698,812.33` in revenue)** across three New York City Maven Roasters coffee shop locations from **January 2023 through June 2023**.

---

## Project Overview

Maven Roasters operates three NYC coffee shops (**Hell's Kitchen**, **Astoria**, and **Lower Manhattan**). Management needs a centralized, interactive Business Intelligence solution to evaluate top-line sales momentum, pinpoint intraday peak hours, understand product mix economics, and tailor store-level operating and merchandising strategies.

### Key Headline Metrics (Jan – Jun 2023)

| Metric | Value | Context |
| :--- | :---: | :--- |
| **Total Revenue** | **`$698,812.33`** | `+103.83%` growth from Jan (`$81.7K`) to Jun (`$166.5K`) |
| **Total Transactions** | **`149,116`** | `823.8` average transactions per day across `181` days |
| **Total Quantity Sold** | **`214,470`** | `1.44` average items per transaction |
| **Average Transaction Value (ATV)** | **`$4.69`** | Highest at Lower Manhattan (`$4.81`) |
| **Average Selling Price (ASP)** | **`$3.26`** | Weighted average price per unit sold |

> **Scope Note:** The Maven Analytics dataset contains transactional revenue, unit price, and quantity data, but does **not** include product costs (COGS) or operating expenses. Accordingly, all analyses measure top-line revenue and pricing dynamics without fabricating profit margins.

---

## Business Problem

Management sought data-driven answers across four analytical pillars:
1. **Sales Performance:** Overall revenue, transaction volume, basket metrics, monthly trajectory, and Month-over-Month (MoM) growth.
2. **Time-Based Demand:** Peak hours, day-of-week patterns, daypart concentration (Morning / Afternoon / Evening), and weekday vs. weekend behavior.
3. **Product Performance:** Category revenue vs. volume contribution, top/bottom SKUs, high-volume/low-revenue items, and category-to-SKU drill-downs.
4. **Store Performance:** Location rankings, ATV differences, store-specific hourly demand curves, and category mix variances across NYC neighborhoods.

---

## Dataset Description

- **Source:** [Maven Analytics — Coffee Shop Sales](https://mavenanalytics.io/data-playground/coffee-shop-sales)
- **Raw File:** [Coffee Shop Sales.xlsx](Coffee%20Shop%20Sales.xlsx) (preserved unmodified; `149,116` rows × `11` columns)
- **Locations (`3`):** Hell's Kitchen (`StoreID = 8`), Astoria (`StoreID = 3`), Lower Manhattan (`StoreID = 5`)
- **Catalog (`80` SKUs):** `9` Product Categories and `29` Product Types

---

## Tools & Technologies

- **Power BI Desktop** (`.pbip` TMDL Semantic Model + `.pbit` Template + Classic Report JSON + Custom Theme JSON)
- **Power Query (M)** for reproducible ingestion, trimming, typing, validation, and Star Schema shaping
- **DAX (34 Measures)** organized in a dedicated `_Measures` table with time intelligence, ranking, contribution %, and dynamic titles
- **Python (`pandas`, `numpy`, `matplotlib`, `python-pptx`, `xlsxwriter`)** for automated data QA, cleaned workbook export, visual validation, and executive presentation generation

---

## Data Cleaning Process (Power Query)

Full documentation: [docs/Data_Cleaning_and_Preparation.md](docs/Data_Cleaning_and_Preparation.md) | M Scripts: [powerbi/power_query/](powerbi/power_query/)

Key audit discoveries & transformations (with **zero rows deleted**):
1. **Whitespace Trimming (`Text.Trim`):** Cleaned leading/trailing spaces detected on **`1,952` rows** in `product_detail`.
2. **Type Enforcement & Derived Fields:** Cast Excel serial dates/times to `date` and `time`; derived `Revenue = TransactionQty * UnitPrice` and `TimeKey = Hour * 100 + Minute`.
3. **Transaction ID Gap Audit:** Identified `340` missing sequential IDs between `1` and `149,456` (voided POS receipts); `0` duplicates and `0` nulls. Preserved original IDs for auditability.
4. **Multi-Price SKU Discovery:** Discovered `15` `ProductID`s with `2–4` distinct `unit_price` values (e.g., Lower Manhattan `~25%` pastry surcharges and `Organic Decaf Blend` priced `$12.00`–`$28.00`). **Decision:** Kept `UnitPrice` in `FactSales` rather than `DimProduct`.
5. **Outlier Preservation:** Retained `10` recurring `$360.00` bulk orders (`8 × $45.00` *Civet Cat* beans at Hell's Kitchen) and `5` bulk mug/cup orders (`$56–$72`) as valid high-value sales.
6. **Cleaned Outputs:** [data/cleaned/Coffee_Shop_Sales_Cleaned.xlsx](data/cleaned/Coffee_Shop_Sales_Cleaned.xlsx) and normalized CSVs in [data/cleaned/](data/cleaned/).

---

## Data Modeling (Star Schema)

Full documentation: [docs/Data_Model_Documentation.md](docs/Data_Model_Documentation.md)

![Star Schema Data Model](screenshots/data_model_star_schema.png)

- **Fact Table:** `FactSales` (`149,116` rows)
- **Dimension Tables:** `DimDate` (`181` continuous days, marked as **Official Date Table**), `DimTime` (`1,440` minute rows), `DimProduct` (`80` SKUs with 3-level `Product Hierarchy`), `DimStore` (`3` NYC locations)
- **Measures Table:** `_Measures` (`34` measures across 5 display folders)
- **Relationships:** 4 single-direction Many-to-One (`* : 1`) relationships; technical foreign keys and sort columns hidden from Report View.

---

## DAX Measures

Full documentation: [docs/DAX_Measures_Documentation.md](docs/DAX_Measures_Documentation.md) | Source: [powerbi/dax/all_measures.dax](powerbi/dax/all_measures.dax)

- **Core KPIs (9):** `Total Revenue`, `Total Transactions`, `Total Quantity Sold`, `Average Transaction Value`, `Average Items per Transaction`, `Average Selling Price`, `Active Days`, `Average Daily Revenue`, `Average Daily Transactions`
- **Time Intelligence (7):** `Previous Month Revenue`, `MoM Revenue Change`, `MoM Revenue Growth %`, `Previous Month Transactions`, `MoM Transactions Growth %`, `Month-to-Date Revenue`, `Running Total Revenue`
- **Product & Store Analysis (11):** Contribution %, `RANKX` rankings, store-level ATV
- **Dynamic UX (7):** Filter-aware dynamic titles, directional MoM growth indicator (`▲`/`▼`), conditional hex color formatting

---

## Dashboard Pages & Screenshots

### Page 1: Executive Overview
![Executive Overview](screenshots/page1_executive_overview.png)

### Page 2: Sales & Time Analysis
![Sales & Time Analysis](screenshots/page2_sales_time_analysis.png)

### Page 3: Product Performance
![Product Performance](screenshots/page3_product_performance.png)

### Page 4: Store Performance
![Store Performance](screenshots/page4_store_performance.png)

> Interactive Power BI features built into the report model: Date, Store, Category, and Month slicers; custom coffee-themed styling; dynamic chart titles; Day × Hour conditional heatmap; Category → Type → Detail drill-down; hidden `Store Detail` drill-through page; hidden `Sales Tooltip` report page; page navigation buttons; and a `Reset Filters` bookmark.

---

## Key Business Insights

Full report: [docs/Business_Insights_and_Recommendations.md](docs/Business_Insights_and_Recommendations.md)

1. **Explosive H1 Expansion (`+103.8%`) & the February Calendar Effect:** Monthly revenue more than doubled from January (`$81,678`) to June (`$166,486`). February's apparent `-6.77%` dip is purely a 28-day calendar artifact—daily run-rate actually **increased `+3.21%`** (`$2,635/day` → `$2,719/day`).
2. **Morning Rush Concentration (`8–10 AM = 36.7%` of Revenue):** Morning hours (`6–11 AM`) capture **`55.56%`** (`$388,289`) of revenue, peaking at **10:00 AM** (`$88,673`, `18,545` tx).
3. **Weekday vs. Weekend Daily Parity:** Although weekdays account for `72.1%` of total revenue (`130` days), average daily revenue is nearly identical—**`$3,873.75/day`** on weekdays vs. **`$3,827.94/day`** on weekends (`-1.18%`).
4. **High-Volume, Low-Revenue Paradox:** `Coffee` (`38.6%`) and `Tea` (`28.1%`) drive two-thirds of revenue, while `Flavours` syrups represent **`4.90%` of units (`10,511`)** but only **`1.20%` of revenue (`$8,409`, `$0.80` ASP)**. Meanwhile, `Earl Grey Rg` is #1 in volume (`4,708` units) yet ranks outside the top 10 in revenue (`$11,770`).
5. **Distinct NYC Store Personalities:**
   - **Hell's Kitchen (#1, `$236,511` / `33.8%`):** Dominates whole-bean sales (`$18,635`), but lags severely in `Branded` merch (`$1,942` vs `$6,208` at Lower Manhattan).
   - **Astoria (#2, `$232,244` / `33.2%`):** Achieves near-parity despite opening 1 hour later and closing 1 hour earlier (`7 AM–7 PM`), outperforming both Manhattan stores every hour from 12 PM to 7 PM (`$15.2K–$16.9K/hr`).
   - **Lower Manhattan (#3, `$230,057` / `32.9%`):** Highest ATV (`$4.81`) and unit volume (`71,742`), driven by an intense **6–7 AM commuter surge** followed by a sharp drop after 6 PM (`$737` at 7 PM; `$299` at 8 PM).

---

## Business Recommendations

1. **Optimize Store Hours:** Trim Lower Manhattan's low-yield evening hours (`7–9 PM`, `<$1,050` total over 6 months) and pilot extending Astoria to `6:00 AM–8:59 PM` where afternoon/evening demand remains strong.
2. **Drive Morning Combo Attach & Size Upgrades:** Pair brewed coffee/tea orders with morning bakery bundles (`1.44` items/tx baseline) and incentivize `Rg → Lg` upgrades during the 8–10 AM rush.
3. **Fix Hell's Kitchen Merchandise Placement:** Cross-merchandise *I Need My Bean!* mugs and tumblers alongside Hell's Kitchen's strong whole-bean display to close its `$4.3K` merch gap.
4. **Standardize POS Pricing Governance:** Audit and harmonize the `15` multi-price SKUs (especially Lower Manhattan bakery variances and `Organic Decaf Blend` price tiers).

---

## Repository Structure

```text
Coffee_Shop_Sales/
├── Coffee Shop Sales.xlsx                       # Original unmodified Maven Analytics dataset
├── README.md
├── data/
│   ├── validation_report.json                   # Complete verified analytical ground truth
│   └── cleaned/
│       ├── Coffee_Shop_Sales_Cleaned.xlsx       # Multi-sheet cleaned Star Schema workbook
│       ├── FactSales.csv
│       ├── DimDate.csv
│       ├── DimTime.csv
│       ├── DimProduct.csv
│       └── DimStore.csv
├── powerbi/
│   ├── Maven_Roasters_Coffee_Shop_Sales.pbit    # Power BI Template (opens in Power BI Desktop)
│   ├── Maven_Roasters_Coffee_Shop_Sales.pbip    # Power BI Project (TMDL + Report JSON)
│   ├── Maven_Roasters_Coffee_Shop_Sales.SemanticModel/
│   ├── Maven_Roasters_Coffee_Shop_Sales.Report/
│   ├── Open_in_PowerBI.ps1                      # Convenience PowerShell launcher
│   ├── theme/CoffeeShopTheme.json
│   ├── power_query/*.pq                         # Modular Power Query M scripts
│   └── dax/all_measures.dax                     # Full 34-measure DAX catalog
├── docs/
│   ├── Data_Cleaning_and_Preparation.md
│   ├── Data_Model_Documentation.md
│   ├── DAX_Measures_Documentation.md
│   ├── Business_Insights_and_Recommendations.md
│   └── QA_Validation_Report.md
├── presentation/
│   └── Maven_Roasters_BI_Presentation.pptx      # 12-slide Executive PowerPoint deck
├── screenshots/
│   ├── page1_executive_overview.png
│   ├── page2_sales_time_analysis.png
│   ├── page3_product_performance.png
│   ├── page4_store_performance.png
│   └── data_model_star_schema.png
└── scripts/
    ├── 01_data_prep_and_analysis.py
    ├── 02_build_powerbi_project.py
    ├── 03_generate_dashboard_visuals.py
    ├── 04_generate_presentation.py
    └── 05_qa_verify.py
```

---

## How to Use the Project

1. **Open in Power BI Desktop:**
   - Run `powerbi/Open_in_PowerBI.ps1` (or double-click [powerbi/Maven_Roasters_Coffee_Shop_Sales.pbit](powerbi/Maven_Roasters_Coffee_Shop_Sales.pbit) / [powerbi/Maven_Roasters_Coffee_Shop_Sales.pbip](powerbi/Maven_Roasters_Coffee_Shop_Sales.pbip)).
   - Confirm the `SourceFilePath` parameter points to `Coffee Shop Sales.xlsx` in your workspace folder and click **Load**.
   - Click **File → Save As** to save the live VertiPaq-cached `.pbix` file (`Maven_Roasters_Coffee_Shop_Sales.pbix`).
   *(Note: `.pbit` and `.pbip` are provided directly because a compiled binary `.pbix` requires Power BI Desktop's proprietary VertiPaq engine at save time.)*
2. **Re-run Data Prep & QA Verification:**
   ```powershell
   python scripts/01_data_prep_and_analysis.py
   python scripts/05_qa_verify.py
   ```

---

## Dataset Source & License

- **Dataset:** [Coffee Shop Sales — Maven Analytics Data Playground](https://mavenanalytics.io/data-playground/coffee-shop-sales) (Public Domain / Educational Portfolio Use, fictional chain *Maven Roasters*).
