# Phase 4: DAX Measures Documentation & Validation

**Project:** Supply Chain & Logistics Analytics (DataCo Smart Supply Chain)  
**DAX Source Library:** [`powerbi/DAX/All_Measures.dax`](../powerbi/DAX/All_Measures.dax)  
**Validation Output:** [`docs/dax_validation_results.json`](dax_validation_results.json)  
**Calculation Table:** `_Measures` (dedicated display-folder container)

---

## 1. Calculation Governance Rules

1. **Primary Revenue = `Net Sales`** (`Gross Sales - Discount Amount`), matching the agreed project convention.
2. **Order-Level Grain Safety:** Delivery status, late flag, and shipping days repeat across multi-item orders in `FactOrders`. Operational measures therefore iterate at **`DISTINCT Order Id` grain** (`DISTINCTCOUNT` / `SUMMARIZE(..., FactOrders[Order Id], ...)`) to prevent double counting.
3. **Valid vs. All Orders Denominator:** Delivery Rate % defaults to **Valid / Shipped Orders** (`Is Valid Order = 1`, `62,897` orders), excluding `CANCELED` (`1,367`) and `SUSPECTED_FRAUD` (`1,488`). Both Valid and All-Orders variants are provided for transparency.
4. **No Fabricated Shipping Cost KPI:** The DataCo dataset contains **no freight/shipping cost column**. Rather than inventing a proxy, operational efficiency is measured via `Avg Actual Shipping Days`, `Avg Scheduled Shipping Days`, `Avg Shipping Delay Days`, and `Late Delivery Rate %`.

---

## 2. Validated Financial KPIs (`01 Financial KPIs`)

| Measure | Grain | Business Meaning | Validated Value | Format |
|---|---|---|---|---|
| `Total Gross Sales` | Item | List price × quantity before discounts | `$36,784,735.01` | `$#,##0.00` |
| `Total Discount Amount` | Item | Total promotional discounts granted | `$3,730,378.40` | `$#,##0.00` |
| `Discount Rate %` | Item | Weighted discount share of Gross Sales | `10.14%` | `0.00%` |
| **`Total Net Sales`** | Item | **Primary Revenue** (after discounts) | **`$33,054,402.38`** | `$#,##0.00` |
| **`Total Profit`** | Item | Net earnings across all line items | **`$3,966,902.97`** | `$#,##0.00` |
| **`Profit Margin %`** | Item | Profit ÷ Net Sales (dynamic weighted ratio) | **`12.00%`** | `0.00%` |
| `Profit Margin on Gross %` | Item | Profit ÷ Gross Sales | `10.78%` | `0.00%` |
| `Total Quantity Sold` | Item | Total units sold | `384,079` | `#,##0` |
| `Total Order Items` | Item | Total line items in `FactOrders` | `180,519` | `#,##0` |
| **`Total Orders`** | Order | Distinct customer orders placed | **`65,752`** | `#,##0` |
| `Valid Orders` | Order | Orders excluding `CANCELED` & `SUSPECTED_FRAUD` | `62,897` (`95.66%`) | `#,##0` |
| `Canceled & Fraud Orders` | Order | Orders lost to cancellation or fraud flags | `2,855` (`4.34%`) | `#,##0` |
| `Canceled & Fraud Net Sales` | Item | Gross revenue value at risk from canceled/fraud orders | `$1,409,737.30` | `$#,##0.00` |
| `Average Order Value` | Order | Net Sales ÷ Total Orders | `$502.71` | `$#,##0.00` |
| `Average Profit per Order` | Order | Profit ÷ Total Orders | `$60.33` | `$#,##0.00` |
| `Avg Items per Order` | Order | Basket depth (drops from ~3.0 to 1.0 in Oct 2017+) | `2.75` | `0.00` |
| `Loss-Making Items` | Item | Line items with `Profit < $0` | `33,784` (`18.71%`) | `#,##0` |
| `Loss-Making Dollars` | Item | Cumulative loss across negative-profit line items | `-$3,883,547.35` | `$#,##0.00` |

---

## 3. Validated Time Intelligence KPIs (`02 Time Intelligence`)

| Measure | Validated Value | Caveat / Interpretation |
|---|---|---|
| `2015 Net Sales` / `Profit` | `$11,089,543.55` / `$1,318,856.90` | Full year (12 months; avg ~3.0 items/order) |
| `2016 Net Sales` / `Profit` | `$11,055,996.76` / `$1,310,119.07` | Full year (`-0.30%` sales, `-0.66%` profit YoY) |
| `2017 Net Sales` / `Profit` | `$10,610,910.01` / `$1,304,085.11` | **Oct–Dec 2017 regime shift** (1.0 item/order) drives `-4.03%` sales dip (`-0.46%` profit) |
| `2018 YTD Net Sales` | `$297,952.05` | **January 2018 only** (Pacific Asia only) — do not compare directly to full years |
| `Net Sales by Ship Date` | Uses `USERELATIONSHIP` | Activates inactive `FactOrders[Shipping Date] → DimDate[Date]` relationship |

---

## 4. Validated Operational & Shipping KPIs (`03 Operational & Shipping KPIs`)

| Measure | Grain | Business Meaning | Validated Value |
|---|---|---|---|
| `Late Delivery Orders` | Order | Valid orders delivered after scheduled SLA | `36,048` |
| `On-Time & Early Orders` | Order | Valid orders delivered on or before SLA (`Advance` + `On Time`) | `26,849` (`15,127` early + `11,722` exact) |
| **`Late Delivery Rate %`** | Order | **Primary Ops KPI:** Late Valid Orders ÷ Valid Orders | **`57.31%`** |
| **`On-Time Delivery Rate %`** | Order | On-Time & Early Valid Orders ÷ Valid Orders | **`42.69%`** |
| `Late Delivery Rate % (All Orders)` | Order | Late Orders ÷ All 65,752 Orders (reference comparison) | `54.82%` |
| `Avg Actual Shipping Days` | Order | Mean actual days to ship (valid orders) | `3.50 days` |
| `Avg Scheduled Shipping Days` | Order | Mean promised SLA days (valid orders) | `2.94 days` |
| `Avg Shipping Delay Days` | Order | Mean `Actual - Scheduled` days (valid orders) | `+0.57 days` |
| `Net Sales on Late Orders` | Order/Item | Revenue tied to late-delivered valid orders | `$18,082,555.30` |
| `Simulated Late Rate % (SLA Realigned)` | Order | What-if late rate if First Class SLA = 2d & Second Class SLA = 4d | **`34.26%`** (`21,551` orders) |

---

## 5. Validated Customer & Product KPIs (`04 Customer` & `05 Product`)

| Measure | Validated Value | Business Meaning |
|---|---|---|
| `Total Customers` | `20,652` | Distinct ordering customers (`20,261` with valid orders) |
| `Revenue per Customer` | `$1,600.54` | Lifetime Net Sales ÷ Total Customers |
| `Profit per Customer` | `$192.08` | Lifetime Profit ÷ Total Customers |
| `Avg Orders per Customer` | `3.18` | Total Orders ÷ Total Customers |
| `Repeat Customers` / `Rate %` | `11,768` / `56.98%` | Customers placing 2+ orders across 2015–2018 |
| `Top 10 Customers Net Sales` | `$82,426.28` (`0.25%`) | Highly fragmented B2C/SMB customer base (low key-account risk) |
| `Top 20% Customers Revenue Share %` | `49.94%` | Moderate Pareto concentration |
| `Total Products` | `118` | Across 51 `Category Display Name`s & 11 Departments |
| `Loss-Making Products` | `3` | SKUs with cumulative net `Profit < $0` |
| `Top Category by Profit` | `Fishing` (`$756,220.77`, `19.06%`) | Single SKU drives entire category (see catalog caveat in Insights) |
| `Top Product by Revenue & Profit` | `Field & Stream Sportsman 16 Gun Fire Safe` | `$6,226,935.29` Net Sales / `$756,220.77` Profit |

---

## 6. Cross-Check Against Python Source Validation

Every measure above was independently computed in [`scripts/phase5_eda_rca.py`](../scripts/phase5_eda_rca.py) and reconciled against raw `DataCoSupplyChainDataset.csv` (`diff = $0.000000` on Gross Sales, Discount Amount, Net Sales, and Profit). When loaded in Power BI Desktop, verify these 6 anchor cards immediately after refresh:
1. `Total Net Sales` = **`$33.05M`** (`$33,054,402.38`)
2. `Total Profit` = **`$3.97M`** (`$3,966,902.97`)
3. `Profit Margin %` = **`12.00%`**
4. `Total Orders` = **`65,752`** (`Valid Orders` = **`62,897`**)
5. `Late Delivery Rate %` = **`57.31%`** (Valid)
6. `Total Customers` = **`20,652`**
