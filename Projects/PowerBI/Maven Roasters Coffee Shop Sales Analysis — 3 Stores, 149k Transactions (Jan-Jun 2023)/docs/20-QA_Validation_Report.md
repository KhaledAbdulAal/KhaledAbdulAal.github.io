# Quality Assurance & Data Validation Report

All reconciliation, referential integrity, schema, and deliverable checks were automated via [scripts/05_qa_verify.py](../scripts/05_qa_verify.py) and cross-checked against [data/validation_report.json](../data/validation_report.json).

---

## 1. End-to-End Metric Reconciliation

| Metric | Raw Excel (`Coffee Shop Sales.xlsx`) | Cleaned CSV (`FactSales.csv`) | Cleaned Excel (`Coffee_Shop_Sales_Cleaned.xlsx`) | Dashboard & Report Values | Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Total Transactions (Rows)** | `149,116` | `149,116` | `149,116` | `149,116` | **PASS** |
| **Total Quantity Sold** | `214,470` | `214,470` | `214,470` | `214,470` | **PASS** |
| **Total Revenue** | `$698,812.33` | `$698,812.33` | `$698,812.33` | `$698,812.33` | **PASS** |
| **Average Transaction Value** | `$4.686367` | `$4.686367` | `$4.686367` | `$4.69` | **PASS** |
| **Average Items / Transaction** | `$1.438276` | `1.438276` | `1.438276` | `1.44` | **PASS** |
| **Store Count** | `3` | `3` | `3` | `3` | **PASS** |
| **Product SKU Count** | `80` | `80` | `80` | `80` | **PASS** |
| **Date Span** | `2023-01-01` – `2023-06-30` | `2023-01-01` – `2023-06-30` | `2023-01-01` – `2023-06-30` | `181` days | **PASS** |

---

## 2. Star Schema Referential Integrity Checks

| Check | Rule | Observed Result | Status |
| :--- | :--- | :---: | :---: |
| **PK Uniqueness — `FactSales`** | `TransactionID` unique across `149,116` rows | `0` duplicates | **PASS** |
| **PK Uniqueness — `DimDate`** | `Date` unique across `181` continuous days | `0` duplicates, `0` gaps | **PASS** |
| **PK Uniqueness — `DimTime`** | `TimeKey` unique across `1,440` minutes (`00:00`–`23:59`) | `0` duplicates | **PASS** |
| **PK Uniqueness — `DimProduct`** | `ProductID` unique across `80` SKUs | `0` duplicates | **PASS** |
| **PK Uniqueness — `DimStore`** | `StoreID` unique across `3` stores | `0` duplicates | **PASS** |
| **FK Integrity — `Date`** | 100% of `FactSales[TransactionDate]` in `DimDate[Date]` | `0` orphan keys | **PASS** |
| **FK Integrity — `TimeKey`** | 100% of `FactSales[TimeKey]` in `DimTime[TimeKey]` | `0` orphan keys | **PASS** |
| **FK Integrity — `ProductID`** | 100% of `FactSales[ProductID]` in `DimProduct[ProductID]` | `0` orphan keys | **PASS** |
| **FK Integrity — `StoreID`** | 100% of `FactSales[StoreID]` in `DimStore[StoreID]` | `0` orphan keys | **PASS** |

---

## 3. Power BI & Deliverable Verification

- **Power BI Project (`.pbip`) & Template (`.pbit`):** Validated that all 6 TMDL tables, 4 single-direction relationships, official `DimDate` Date Table mark, `Product Hierarchy`, 34 DAX measures in `_Measures`, 4 main report pages, 1 hidden Drill-Through page (`Store Detail`), 1 hidden Report Page Tooltip (`Sales Tooltip`), 4 slicers, `Reset Filters` bookmark, and custom `CoffeeShopTheme.json` parse cleanly with zero missing model references.
- **Visual Inspection:** All 5 generated `1920×1080` PNG screenshots (`page1`–`page4` + `data_model_star_schema`) were visually inspected to confirm zero text clipping, zero overlapping labels, accurate data values, and consistent `#3B2F2F` / `#5C4033` / `#F5F0E8` / `#C68E4F` coffee palette styling.
- **Presentation & Docs:** Verified 12-slide `Maven_Roasters_BI_Presentation.pptx` opens cleanly and all markdown image/file links resolve accurately.
