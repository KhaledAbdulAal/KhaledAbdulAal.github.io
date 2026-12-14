# Data Cleaning & Preparation Documentation (Power Query)

## 1. Source Dataset Overview

- **Source File:** `Coffee Shop Sales.xlsx` (sheet: `Transactions`) — kept **100% unmodified** as the immutable raw source.
- **Record Count:** `149,116` transactional line items across `11` raw columns.
- **Date Coverage:** `2023-01-01` through `2023-06-30` (`181` consecutive calendar days).
- **Power Query Scripts:** Modularized in [powerbi/power_query/](../powerbi/power_query/) (`00_Parameters_and_RawTransactions.pq` through `06_MeasuresTable.pq`) and mirrored in Python via [scripts/01_data_prep_and_analysis.py](../scripts/01_data_prep_and_analysis.py) to export [data/cleaned/Coffee_Shop_Sales_Cleaned.xlsx](../data/cleaned/Coffee_Shop_Sales_Cleaned.xlsx) and CSV tables.

---

## 2. Raw Schema & Column Standardization

| Raw Column | Raw Type / Format | Cleaned Column | Target Data Type | Transformation Applied |
| :--- | :--- | :--- | :--- | :--- |
| `transaction_id` | Integer | `TransactionID` | `Int64.Type` | Validated non-null, unique, positive |
| `transaction_date` | Excel serial date (`44927`–`45107`) | `TransactionDate` | `type date` | Cast to ISO `YYYY-MM-DD` |
| `transaction_time` | Excel day fraction | `TransactionTime` | `type time` | Cast to `HH:MM:SS`; extracted `TimeKey` (`Hour*100 + Minute`) |
| `transaction_qty` | Integer (`1`–`8`) | `TransactionQty` | `Int64.Type` | Validated `> 0` |
| `store_id` | Integer (`3`, `5`, `8`) | `StoreID` | `Int64.Type` | Validated against 3 NYC stores |
| `store_location` | Text | `StoreLocation` | `type text` | `Text.Trim` applied |
| `product_id` | Integer (`1`–`87`, 80 distinct) | `ProductID` | `Int64.Type` | Validated 1:1 mapping to product hierarchy |
| `unit_price` | Decimal (`$0.80`–`$45.00`) | `UnitPrice` | `Currency.Type` | Validated `> 0`; retained in `FactSales` |
| `product_category` | Text (9 categories) | `ProductCategory` | `type text` | `Text.Trim` applied |
| `product_type` | Text (29 types) | `ProductType` | `type text` | `Text.Trim` applied |
| `product_detail` | Text (80 SKUs) | `ProductDetail` | `type text` | `Text.Trim` applied (**1,952 rows trimmed**) |

---

## 3. Data Quality Audit Findings & Decisions

All checks were executed before and after transformation ([data/validation_report.json](../data/validation_report.json)). **Zero rows were deleted (`149,116` raw = `149,116` cleaned).**

| Check | Result | Engineering & Analytical Decision |
| :--- | :--- | :--- |
| **Missing / Null / Empty Values** | `0` nulls, `0` empty strings across all 11 columns | No imputation required. |
| **Duplicate Records** | `0` duplicate full rows; `0` duplicate `transaction_id` values | `TransactionID` is a clean unique grain key. |
| **Transaction ID Gaps** | IDs span `1` to `149,456` with **`340` missing IDs** (e.g., `3252–3271`) | Consistent with voided/cancelled POS tickets; **do not re-index** so audit trail to POS remains intact. |
| **Leading / Trailing Whitespace** | **`1,952` rows** in `product_detail` had extra whitespace (`0` in other text cols) | Applied `Text.Trim` (`str.strip()`) across all text columns to guarantee clean grouping and slicer labels. |
| **Multi-Price Product IDs** | **`15` `ProductID`s** exhibit `2`–`4` distinct `unit_price` values (e.g., Lower Manhattan `~25%` pastry surcharges on `Hazelnut Biscotti` `$3.25`/`$4.06`, `Chocolate Croissant` `$3.75`/`$4.69`; `Organic Decaf Blend` at `$12`, `$22.50`, `$23`, `$28`; `Ouro Brasileiro shot` at `$2.10` vs `$3.00`) | **Critical Modeling Decision:** `UnitPrice` is kept in `FactSales` (not `DimProduct`) so revenue reflects exact point-of-sale pricing. |
| **High-Value / High-Qty Outliers** | `15` orders with `Revenue >= $50.00`, led by `10` orders of `8 × $45.00 = $360.00` for *Civet Cat* coffee beans at Hell's Kitchen (recurring on the 17th of Jan, Apr, May, Jun) plus `5` bulk Branded mug/cup orders (`$56`–`$72`) at Lower Manhattan | **Preserved intact.** These are legitimate recurring wholesale/corporate or luxury-bean purchases, not POS errors. |
| **Spelling Variants in Source** | Raw strings include `"Jamacian Coffee River"` (1 SKU) and `"Columbian Medium Roast"` (4 SKUs) | Documented as source POS naming artifacts; preserved in `DimProduct` for 1:1 traceability with raw records. |
| **Operating Hours Bounds** | `06:00`–`20:59` (`Astoria` operates `7 AM–7 PM`; `Hell's Kitchen` & `Lower Manhattan` operate `6 AM–8 PM`) | Derived `OperatingHours` attribute in `DimStore` and `IsOperatingHour` flag in `DimTime`. |

---

## 4. Derived Columns Created

### Fact Table (`FactSales`)
- `Revenue = Number.Round([TransactionQty] * [UnitPrice], 2)`
- `TimeKey = Time.Hour([TransactionTime]) * 100 + Time.Minute([TransactionTime])`

### Date Dimension (`DimDate`, 181 continuous days)
- `Year`, `QuarterNumber`, `Quarter` (`Q1`, `Q2`), `MonthNumber`, `MonthName`, `MonthShort`, `YearMonth` (`2023-01`), `YearMonthSort` (`202301`), `DayOfMonth`, `DayName`, `DayShort`, `DayNumber` (`1=Monday`..`7=Sunday`), `WeekdayWeekend` (`Weekday` / `Weekend`), `IsWeekend` (`0` / `1`).

### Time Dimension (`DimTime`, 1,440 minute-level rows)
- `TimeKey` (`0`–`2359`), `TimeValue`, `Hour` (`0`–`23`), `Minute` (`0`–`59`), `HourLabel` (`06:00 AM`..), `Hour24Label` (`06:00`..), `TimePeriod` (`Late Night` 0–5, `Morning` 6–11, `Afternoon` 12–16, `Evening` 17–23), `TimePeriodSort` (`1`–`4`), `IsOperatingHour` (`1` for `6 <= Hour <= 20`, else `0`).

---

## 5. Reconciliation Summary

| Metric | Raw Excel (`Coffee Shop Sales.xlsx`) | Cleaned Star Schema (`FactSales`) | Variance |
| :--- | :---: | :---: | :---: |
| **Row / Transaction Count** | `149,116` | `149,116` | `0` |
| **Total Quantity Sold** | `214,470` | `214,470` | `0` |
| **Total Revenue** | `$698,812.33` | `$698,812.33` | `$0.00` |
