# Phase 2: Data Cleaning & Transformation Documentation

**Project:** Supply Chain & Logistics Analytics (DataCo Smart Supply Chain)  
**Source File:** `DataCoSupplyChainDataset.csv` (`Windows-1252` / `latin1`, 180,519 rows × 53 columns)  
**Cleaned Output:** [`data/Cleaned/DataCo_Cleaned.csv`](../data/Cleaned/DataCo_Cleaned.csv) (`UTF-8 BOM`, 180,519 rows × 49 columns)  
**Country Reference:** [`data/Country_Name_Mapping.csv`](../data/Country_Name_Mapping.csv) (164 rows)  
**Reproducible Scripts:**
- Python: [`scripts/phase2_clean_data.py`](../scripts/phase2_clean_data.py)
- Power Query (M): [`powerbi/PowerQuery/01_DataCo_Cleaning.pq`](../powerbi/PowerQuery/01_DataCo_Cleaning.pq)

---

## 1. Guiding Principle: Zero Unjustified Row Removal

Every cleaning transformation preserves **100% of the 180,519 source line items** (65,752 unique orders). Rather than silently deleting outliers or canceled orders, this pipeline **flags** them so executives and analysts can compare:
- **All Orders** (180,519 items / 65,752 orders)
- **Valid / Shipped Orders** (172,765 items / 62,897 orders, excluding `CANCELED` and `SUSPECTED_FRAUD`)
- **Profitable vs. Loss-Making Items** (145,558 profitable / 1,177 break-even / 33,784 loss-making)

---

## 2. Summary of Source Data Issues & Cleaning Actions

| # | Issue Identified | Scope / Volume | Cleaning Action | Business Justification |
|---|---|---|---|---|
| 1 | Character encoding (`latin1` / `Windows-1252`) | Spanish accents across 43+ countries | Load with `Encoding = 1252` / `latin1`; export `utf-8-sig` | Prevents mojibake (`Mxico`, `Japn`) in Power BI visuals and maps. |
| 2 | Exact duplicate columns | 6 pairs (max abs diff = `0.00` on 180,519 rows) | Dropped duplicate copies (see Section 3) | Eliminates redundant memory footprint and confusion in reporting. |
| 3 | Empty, constant, & masked PII columns | 4 columns | Dropped `Product Description`, `Customer Email`, `Customer Password`, `Product Status` | Zero analytical variance (100% null, constant `'XXXXXXXXX'`, or constant `0`). |
| 4 | Sparse / non-analytical columns | 2 columns | Dropped `Order Zipcode` (86.24% null) & `Product Image` (URL) | `Order Zipcode` is populated only for US orders; image URLs are unused in analytics. |
| 5 | Shifted customer address columns | 3 rows (`Customer Id`: `14577`, `17171`, `14046`) | Realigned `Zipcode ← State`, `State ← City`, `City ← Street`, `Street ← "Unknown"` | Fixes corrupted CSV shift (`95758`/`91732` in `Customer State`, `'CA'` in `Customer City`). |
| 6 | Numeric ZIP code truncation | All Puerto Rico / leading-zero ZIPs (e.g. `725`) | Formatted all `Customer Zipcode` values as 5-char zero-padded text (`"00725"`) | Preserves leading zeros required for US/PR postal standards. |
| 7 | Missing `Customer Lname` | 8 rows | Replaced null with `""`; built trimmed `Customer Full Name` | Retains valid customer transactions while preventing `"Null"`/`"nan"` labels. |
| 8 | Leading/trailing & double spaces | `Order Region` (17,925), `Customer Street` (3,036), `Product Name` (1,774), `Category Name` (1,543), `Department Name` (362) | Applied trim + collapse repeated internal spaces on all text columns | Fixes dirty joins/filters such as `'South of  USA '` and `'As Seen on  TV!'`. |
| 9 | Spanish `Customer Country` label | 111,146 rows (`'EE. UU.'`) | Replaced `'EE. UU.'` → `'United States'` | Standardizes English reporting and Power BI Bing/Azure Map geocoding. |
| 10 | Spanish `Order Country` names | 164 unique countries (43 non-ASCII) | Mapped 164/164 Spanish names → English via `Country_Name_Mapping.csv` | Enables accurate global map visuals and consistent English executive reporting. |
| 11 | Duplicate `Category Name` | `Category Name = "Electronics"` spans 2 IDs/Depts (`13` Footwear, `37` Outdoors) | Added `Category Display Name` (`"Electronics (Footwear)"`, `"Electronics (Outdoors)"`) | Prevents unintended aggregation of two distinct categories under one label. |
| 12 | Text date/time columns | 180,519 rows (`MM/DD/YYYY HH:MM`) | Parsed to ISO `Order DateTime`, `Order Date`, `Shipping DateTime`, `Shipping Date` | Required for proper Date table relationships and DAX Time Intelligence. |
| 13 | Unintuitive column names | 17 columns renamed | Renamed to clean business names (see Section 5) | Removes misleading labels (`Late_delivery_risk`, `Order Profit Per Order`, `Sales`). |

---

## 3. Dropped Columns Audit (12 Columns Removed: 53 → 41 Raw → 49 Final)

| Dropped Column | Reason | Verification Proof |
|---|---|---|
| `Benefit per order` | Exact duplicate of `Order Profit Per Order` (`Profit`) | `max_abs_diff = 0.0` across all 180,519 rows |
| `Sales per customer` | Exact duplicate of `Order Item Total` (`Net Sales`) | `max_abs_diff = 0.0` across all 180,519 rows |
| `Order Customer Id` | Exact duplicate of `Customer Id` | `max_abs_diff = 0` across all 180,519 rows |
| `Order Item Cardprod Id` | Exact duplicate of `Product Card Id` (`Product Id`) | `max_abs_diff = 0` across all 180,519 rows |
| `Product Category Id` | Exact duplicate of `Category Id` | `max_abs_diff = 0` across all 180,519 rows |
| `Order Item Product Price` | Exact duplicate of `Product Price` (`Unit Price`) | `max_abs_diff = 0.0` across all 180,519 rows |
| `Product Description` | 100% empty column | 180,519 / 180,519 nulls |
| `Customer Email` | Masked PII placeholder | 1 unique value: `'XXXXXXXXX'` |
| `Customer Password` | Masked PII placeholder | 1 unique value: `'XXXXXXXXX'` |
| `Product Status` | Constant stock flag (zero variance) | 1 unique value: `0` (all available) |
| `Order Zipcode` | Sparse destination postal code | 155,679 / 180,519 nulls (86.24%); populated only for `Estados Unidos` |
| `Product Image` | External HTTP image URL | Not used in analytical modeling or executive reporting |

> **Retention Note on `Store Latitude` & `Store Longitude`:** Retained in the cleaned staging CSV (renamed from `Latitude` and `Longitude`) for auditability. However, inspection revealed noisy/misassigned coordinates (e.g., `United States` spans latitude `-33.94` to `48.78`; `Puerto Rico` spans up to Seattle, WA). Therefore, **destination maps in Phase 3+ must geocode from standardized `Order Country` / `Order Region` / `Order State`, NOT `Store Latitude`/`Store Longitude`.**

---

## 4. Outlier & Status Retention Policy

| Record Subset | Row Count | Share | Decision | Business Rationale |
|---|---|---|---|---|
| **Loss-making line items** (`Profit < 0`) | 33,784 | 18.71% | **Retained & flagged** (`Is Profitable Item = 0`) | Extreme losses (e.g., `SOLE E35 Elliptical` at `-$4,274.98`, `Dell Laptop` at `-$3,442.50`) represent core profitability findings required for Phase 5–8 analysis. |
| **Break-even line items** (`Profit = 0`) | 1,177 | 0.65% | **Retained & flagged** (`Is Profitable Item = 0`) | Valid zero-margin sales; excluded from "profitable" count, included in revenue. |
| **Canceled & Suspected Fraud** (`CANCELED`, `SUSPECTED_FRAUD`) | 7,754 (2,855 orders) | 4.30% | **Retained & flagged** (`Is Valid Order = 0`, `Is Shipped Order = 0`) | Retained so management can quantify lost/fraud revenue (`$1.41M` Net Sales, `$160.5K` Profit), while excluding them from Delivery Rate denominators per agreed project convention. |

> **Source Ratio Note:** `Discount Amount` vs. `Gross Sales × Discount Rate Source` differs by `> $0.02` on 10,029 rows, and `Profit` vs. `Net Sales × Profit Ratio Source` differs by `> $0.05` on 64,495 rows due to rounding/formula inconsistencies in the source dataset. Both source ratios are retained with the suffix `Source` for auditability, while **all DAX KPIs will compute Discount Rate % and Profit Margin % dynamically from dollar sums** (`DIVIDE(SUM(...), SUM(...))`).

---

## 5. Schema Rename & Derived Columns (49 Final Columns)

### Renamed Columns (17)
- `Type` → `Payment Type`
- `Late_delivery_risk` → `Is Late Delivery`
- `Days for shipping (real)` → `Actual Shipping Days`
- `Days for shipment (scheduled)` → `Scheduled Shipping Days`
- `Product Card Id` → `Product Id`
- `Order Item Quantity` → `Quantity`
- `Product Price` → `Unit Price`
- `Sales` → `Gross Sales`
- `Order Item Discount` → `Discount Amount`
- `Order Item Total` → `Net Sales`
- `Order Profit Per Order` → `Profit`
- `Order Item Discount Rate` → `Discount Rate Source`
- `Order Item Profit Ratio` → `Profit Ratio Source`
- `Customer Fname` → `Customer First Name`
- `Customer Lname` → `Customer Last Name`
- `Latitude` → `Store Latitude`
- `Longitude` → `Store Longitude`

### Derived Columns Added (8)
| Column | Definition | Justification |
|---|---|---|
| `Order Date` | `DATE([Order DateTime])` | Clean join key to `DimDate` table in Phase 3. |
| `Shipping Date` | `DATE([Shipping DateTime])` | Secondary date key for inactive `DimDate` relationship. |
| `Category Display Name` | `"Electronics (Footwear)"` / `"Electronics (Outdoors)"` / `[Category Name]` | Disambiguates duplicate category name across two departments. |
| `Customer Full Name` | `TRIM([Customer First Name] & " " & [Customer Last Name])` | Clean label for Top Customers visuals and tooltips. |
| `Shipping Delay Days` | `[Actual Shipping Days] - [Scheduled Shipping Days]` | Quantifies SLA variance (negative = early, 0 = on time, positive = late). |
| `Is Valid Order` | `0` if `Order Status` in `{CANCELED, SUSPECTED_FRAUD}` else `1` | Supports agreed Valid vs. All Orders analytical convention. |
| `Is Shipped Order` | `0` if `Delivery Status = "Shipping canceled"` else `1` | Verifies 100% alignment with `Is Valid Order` (shipment denominator flag). |
| `Is Profitable Item` | `1` if `Profit > 0` else `0` | Fast filtering/counting of profitable vs. loss-making line items. |

---

## 6. Post-Clean Validation & Reconciliation Results

All automated assertions in `scripts/phase2_clean_data.py` passed:

| Check | Expected / Raw Baseline | Cleaned Result | Status |
|---|---|---|---|
| Row Count (`Order Item Id` grain) | 180,519 | 180,519 (0 dupes) | PASS |
| Unique Orders (`Order Id`) | 65,752 | 65,752 | PASS |
| Unique Customers / Products / Categories | 20,652 / 118 / 51 | 20,652 / 118 / 51 (`Category Display Name` unique) | PASS |
| Gross Sales | `$36,784,735.01` | `$36,784,735.01` (`diff = $0.000000`) | PASS |
| Discount Amount | `$3,730,378.40` | `$3,730,378.40` (`diff = $0.000000`) | PASS |
| Net Sales (Primary Revenue) | `$33,054,402.38` | `$33,054,402.38` (`diff = $0.000000`) | PASS |
| Total Profit | `$3,966,902.97` | `$3,966,902.97` (`diff = $0.000000`) | PASS |
| Null values (all 49 columns) | 0 (8 blank last names stored as `""`) | 0 | PASS |
| Leading / trailing / double spaces | 0 across all text columns | 0 | PASS |
| `Customer State` & `Customer Zipcode` | All 2-letter alpha / all 5-digit text | 100% valid | PASS |
| `Order Country` translation | 164 unique English names | 164 / 164 (0 unmapped, 0 collisions) | PASS |
| `Is Valid Order == Is Shipped Order` | 100% row-level match | 172,765 valid / 7,754 canceled+fraud | PASS |
| Date integrity | `Shipping Date >= Order Date`; diff == `Actual Shipping Days` | 100% exact match (`2015-01-01` to `2018-01-31` orders) | PASS |

---

## 7. Known Dataset Limitations Carried Forward

1. **No Shipping Cost / Freight Charge Column:** The source dataset does not track shipping fees or carrier costs; logistics efficiency will be evaluated via SLA variance (`Actual vs. Scheduled Shipping Days`, `Late Delivery Rate %`) and profit impact.
2. **Sequential Market Recording Pattern:** Markets are recorded in rotating multi-quarter waves (e.g., `2015 Q1` = LATAM only; `2016 Q1` = Pacific Asia only; `2018 Q1` = Jan 2018 Pacific Asia only). Time-series visuals must explicitly note this artifact.
3. **Oct 2017 – Jan 2018 Regime Shift:** Average basket size drops abruptly from ~3.0 items/order (`2015-01` to `2017-09`) to `1.00` item/order (`2017-10` to `2018-01`).
4. **Noisy `Store Latitude`/`Store Longitude`:** Retained for audit only; never used for destination geographic mapping.
5. **High-Level `Product` & `Order` Status Caveat:** `Is Late Delivery` (`Late_delivery_risk`) is an order-level attribute repeated across all items in multi-item orders—all delivery KPIs must be evaluated at the **`Order Id` grain** in Phase 4.
