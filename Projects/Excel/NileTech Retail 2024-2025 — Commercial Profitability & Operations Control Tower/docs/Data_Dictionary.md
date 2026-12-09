# NileTech Retail (2024–2025) — Data Dictionary & Business Rules

This document defines the schema, lookup relationships, and financial recognition rules implemented in [`dashboard/NileTech_Retail_2024_2025_Actionable_Dashboard.xlsx`](../dashboard/NileTech_Retail_2024_2025_Actionable_Dashboard.xlsx).

---

## 1. Fact Table: `Sales_Transactions` (`tblSales`, 4,200 Rows)

| Column | Name | Type | Formula / Business Rule |
| :---: | :--- | :--- | :--- |
| `A` | `Order_ID` | Text (PK) | Unique order identifier (`4,200` deduplicated records). |
| `B` | `Order_Date` | Date | Transaction date formatted strictly as `yyyy-mm-dd`. |
| `C` | `Ship_Date` | Date | Dispatch/fulfillment date formatted strictly as `yyyy-mm-dd`. |
| `D` | `Customer_ID` | Text | Customer identifier. |
| `E` | `Customer_Segment` | Text | Standardized segment: `Corporate (B2B)`, `Individual (B2C)`, `Small Business`, `Educational`. |
| `F` | `Branch_ID` | Text (FK) | Foreign key joining to `Branches_Master[Branch_ID]`. |
| `G` | `Product_ID` | Text (FK) | Foreign key joining to `Products_Master[Product_ID]`. |
| `H` | `Quantity` | Integer | Positive unit quantity (`ABS` enforced). |
| `I` | `Unit_Price` | Currency | Selling unit price in EGP. |
| `J` | `Discount_Pct` | Percentage | Order-level discount percentage (`0.0%` when un-discounted). |
| `K` | `Payment_Method` | Text | Cleaned payment channel (`Credit Card`, `Cash`, `Instapay / E-Wallet`, `Installments (ValU/Bank)`, `Bank Transfer`, `Unknown`). |
| `L` | `Order_Status` | Text | Fulfillment outcome: `Completed`, `Returned`, or `Cancelled`. |
| `M` | `Customer_Rating` | Decimal | Post-order satisfaction (`1.0–5.0`). Blanks (`1,189` rows) remain empty to avoid zero-imputation bias. |
| `N` | `Unit_Cost` | Currency | Enriched via `INDEX/MATCH` from `Products_Master[Unit_Cost_EGP]`. |
| `O` | `Product_Name` | Text | Enriched via `INDEX/MATCH` from `Products_Master[Product_Name]`. |
| `P` | `Category` | Text | Enriched via `INDEX/MATCH` from `Products_Master[Category]`. |
| `Q` | `Brand` | Text | Enriched via `INDEX/MATCH` from `Products_Master[Brand]`. |
| `R` | `Region` | Text | Enriched via `INDEX/MATCH` from `Branches_Master[Region]`. |
| `S` | `Channel_Type` | Text | Enriched via `INDEX/MATCH` from `Branches_Master[Channel_Type]`. |
| `T` | `Branch_Name` | Text | Enriched via `INDEX/MATCH` from `Branches_Master[Branch_Name]`. |
| `U` | `Gross_Sales` | Currency | `= Quantity * Unit_Price` |
| `V` | `Discount_Amount` | Currency | `= Gross_Sales * Discount_Pct` |
| `W` | `Net_Revenue` | Currency | **Realized revenue only:** `= IF(Order_Status="Completed", Gross_Sales - Discount_Amount, 0)` |
| `X` | `COGS` | Currency | **Completed orders only:** `= IF(Order_Status="Completed", Quantity * Unit_Cost, 0)` |
| `Y` | `Gross_Profit` | Currency | `= Net_Revenue - COGS` |
| `Z` | `Lead_Time_Days` | Integer | `= Ship_Date - Order_Date` |
| `AA` | `Gross_Margin_Pct` | Percentage | Row-level margin (`""` when `Net_Revenue = 0`); aggregate GM% always uses `SUM(Gross_Profit)/SUM(Net_Revenue)`. |
| `AB` | `Year` | Integer | `= YEAR(Order_Date)` (`2024` or `2025`). |
| `AC` | `Month_Num` | Integer | `= MONTH(Order_Date)` (`1` through `12`). |
| `AD` | `Month` | Text | `= TEXT(Order_Date, "[$-en-US]mmm")` (locale-safe English month abbreviation). |

---

## 2. Dimension Tables
- **`Products_Master` (`tblProducts`, 15 SKUs):** `Product_ID`, `Product_Name`, `Category`, `Brand`, `Unit_Cost_EGP`, `Unit_Price_EGP`, `Standard_Margin_EGP`, `Standard_Margin_Pct`.
- **`Branches_Master` (`tblBranches`, 8 Locations):** `Branch_ID`, `Branch_Name`, `Region` (`Greater Cairo`, `Alexandria & Delta`, `Upper Egypt`, `E-Commerce`), `Channel_Type` (`Flagship Store`, `Retail Store`, `Online Channel`), `Branch_Manager`.

---

## 3. Core Analytical Definitions
- **Order Leakage Rate %:** `(Cancelled Orders + Returned Orders) / Total Placed Orders` (`34.17%` blended).
- **Revenue-Weighted Gross Margin %:** `SUM(Gross_Profit) / SUM(Net_Revenue)` (`18.48%` blended; never unweighted row average).
- **Customer Satisfaction (Avg Rating):** Computed via `AVERAGEIFS(..., Customer_Rating, ">0")` across the `3,011` valid ratings (`3.80 / 5.00`).
