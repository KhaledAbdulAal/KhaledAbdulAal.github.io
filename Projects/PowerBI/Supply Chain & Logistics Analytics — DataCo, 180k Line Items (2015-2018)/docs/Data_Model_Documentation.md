# Phase 3: Data Model Documentation (Star Schema)

**Project:** Supply Chain & Logistics Analytics (DataCo Smart Supply Chain)  
**Architecture:** Kimball Enterprise Star Schema (Single-Direction Filtering)  
**Builder Script:** [`scripts/phase3_build_star_schema.py`](../scripts/phase3_build_star_schema.py)  
**Power Query Script:** [`powerbi/PowerQuery/02_Star_Schema_Queries.pq`](../powerbi/PowerQuery/02_Star_Schema_Queries.pq)  
**Output Directory:** [`data/StarSchema/`](../data/StarSchema/)

---

## 1. Visual Data Model Diagram (ERD)

A high-resolution visual diagram is also saved at [`screenshots/Data_Model_Diagram.png`](../screenshots/Data_Model_Diagram.png).

```mermaid
erDiagram
    DimDate ||--o{ FactOrders : "Order Date (Active, 1:M)"
    DimDate ||..o{ FactOrders : "Shipping Date (Inactive, 1:M)"
    DimCustomer ||--o{ FactOrders : "Customer Id (Active, 1:M)"
    DimProduct ||--o{ FactOrders : "Product Id (Active, 1:M)"
    DimGeography ||--o{ FactOrders : "Geography Key (Active, 1:M)"
    DimShipping ||--o{ FactOrders : "Shipping Key (Active, 1:M)"

    FactOrders {
        int Order_Item_Id PK
        date Order_Date FK
        date Shipping_Date FK
        int Customer_Id FK
        int Product_Id FK
        int Geography_Key FK
        int Shipping_Key FK
        int Order_Id "Degenerate Key"
        datetime Order_DateTime
        datetime Shipping_DateTime
        string Order_Status
        string Payment_Type
        int Is_Valid_Order
        int Is_Shipped_Order
        int Is_Late_Delivery
        int Is_Profitable_Item
        int Actual_Shipping_Days "Order-level"
        int Scheduled_Shipping_Days "Order-level"
        int Shipping_Delay_Days "Order-level"
        int Quantity "Item-level"
        decimal Unit_Price
        decimal Gross_Sales "Item-level"
        decimal Discount_Amount "Item-level"
        decimal Net_Sales "Item-level"
        decimal Profit "Item-level"
        decimal Discount_Rate_Source
        decimal Profit_Ratio_Source
    }

    DimDate {
        date Date PK "Marked as Date Table"
        int Date_Key
        int Year
        string Quarter
        string Year_Quarter
        int Month_Number
        string Month_Name
        string Month_Short
        string Year_Month
        int Year_Month_Sort
        int Week_of_Year
        int Day_of_Month
        int Day_of_Week_Number
        string Day_of_Week_Name
        int Is_Weekend
        int Has_Order_Data
        int Is_Full_Basket_Regime
    }

    DimCustomer {
        int Customer_Id PK
        string Customer_First_Name
        string Customer_Last_Name
        string Customer_Full_Name
        string Customer_Segment
        string Customer_Street
        string Customer_City
        string Customer_State
        string Customer_Country
        string Customer_Zipcode
    }

    DimProduct {
        int Product_Id PK
        string Product_Name
        int Category_Id
        string Category_Name
        string Category_Display_Name
        int Department_Id
        string Department_Name
        decimal List_Price
    }

    DimGeography {
        int Geography_Key PK
        string Market
        string Order_Region
        string Order_Country
        string Order_State
        string Order_City
        string Geo_Display_Name
    }

    DimShipping {
        int Shipping_Key PK
        string Shipping_Mode
        string Delivery_Status
        int Scheduled_Shipping_Days
        int Shipping_Mode_Sort
        int Delivery_Status_Sort
        string Shipping_SLA_Tier
        int Is_Canceled_Delivery
    }
```

---

## 2. Table Inventory & Granularity

| Table Name | Role | Rows | Columns | Primary Key | Grain |
|---|---|---|---|---|---|
| **`FactOrders`** | Fact | 180,519 | 27 | `Order Item Id` | 1 row = 1 order line item |
| **`DimDate`** | Dimension (Date Table) | 1,461 | 20 | `Date` | 1 row = 1 calendar day (`2015-01-01` to `2018-12-31`) |
| **`DimCustomer`** | Dimension | 20,652 | 10 | `Customer Id` | 1 row = 1 unique customer |
| **`DimProduct`** | Dimension | 118 | 8 | `Product Id` | 1 row = 1 unique product SKU (with Category & Department) |
| **`DimGeography`** | Dimension | 3,772 | 7 | `Geography Key` | 1 row = 1 unique `(Market, Region, Country, State, City)` |
| **`DimShipping`** | Dimension | 12 | 8 | `Shipping Key` | 1 row = 1 unique `(Shipping Mode, Delivery Status, SLA)` |
| **`_Measures`** | Calculation Table | 0 (placeholder) | — | — | Dedicated folder container for all DAX measures |

> **Why Full Calendar Years in `DimDate`?**  
> Although orders span `2015-01-01` to `2018-01-31` and shipments reach `2018-02-06`, Power BI Time Intelligence functions (`SAMEPERIODLASTYEAR`, `DATEADD`, `TOTALYTD`) require contiguous, complete calendar years (`2015-01-01` through `2018-12-31`). The `Has Order Data` (`1`/`0`) and `Is Full Basket Regime` (`1`/`0`) flags allow slicers and DAX to restrict visuals cleanly to active data periods.

---

## 3. Relationships Matrix

| From Table (Many) | From Column (FK) | To Table (One) | To Column (PK) | Cardinality | Cross-Filter | Active |
|---|---|---|---|---|---|---|
| `FactOrders` | `Order Date` | `DimDate` | `Date` | Many-to-One (`*:1`) | Single (`Dim → Fact`) | **Yes** |
| `FactOrders` | `Shipping Date` | `DimDate` | `Date` | Many-to-One (`*:1`) | Single (`Dim → Fact`) | **No** (use `USERELATIONSHIP`) |
| `FactOrders` | `Customer Id` | `DimCustomer` | `Customer Id` | Many-to-One (`*:1`) | Single (`Dim → Fact`) | **Yes** |
| `FactOrders` | `Product Id` | `DimProduct` | `Product Id` | Many-to-One (`*:1`) | Single (`Dim → Fact`) | **Yes** |
| `FactOrders` | `Geography Key` | `DimGeography` | `Geography Key` | Many-to-One (`*:1`) | Single (`Dim → Fact`) | **Yes** |
| `FactOrders` | `Shipping Key` | `DimShipping` | `Shipping Key` | Many-to-One (`*:1`) | Single (`Dim → Fact`) | **Yes** |

**Why Single-Direction Filtering Only?**
- Eliminates ambiguous filter propagation paths.
- Maximizes VertiPaq storage engine performance (`SE` scans).
- Avoids unintended cross-filtering between unrelated dimensions (e.g., `DimCustomer` filtering `DimShipping` row counts).
- Whenever a metric needs to evaluate orders by shipment date instead of order date, DAX uses `USERELATIONSHIP(FactOrders[Shipping Date], DimDate[Date])` cleanly.

---

## 4. Key Design Decisions & Performance Impact

1. **Dual-Grain Safety (`Order Item Id` Fact Grain + Order-Level DAX):**
   - Financial measures (`Gross Sales`, `Discount Amount`, `Net Sales`, `Profit`, `Quantity`) are strictly additive at the item grain — zero double counting.
   - Shipping/delivery attributes (`Actual Shipping Days`, `Scheduled Shipping Days`, `Shipping Delay Days`, `Is Late Delivery`) repeat across multi-item orders. DAX wraps order-level KPIs in `SUMMARIZE` / `VALUES(FactOrders[Order Id])` so every order counts **once**.
2. **Surrogate Keys for Composite Dimensions (`DimGeography`, `DimShipping`):**
   - Compact integer keys (`Geography Key`: 1–3,772; `Shipping Key`: 1–12) replace multi-column string joins, improving VertiPaq dictionary compression and speeding up slicer evaluation.
3. **Zero Snowflaking (`DimProduct` Denormalized):**
   - Category (`Category Id`, `Category Display Name`) and Department (`Department Id`, `Department Name`) live directly inside `DimProduct` (only 118 rows), removing unnecessary join hops.
4. **Hidden Technical Columns (Report View Hygiene):**
   - Hidden on `FactOrders`: all foreign keys (`Order Date`, `Shipping Date`, `Customer Id`, `Product Id`, `Geography Key`, `Shipping Key`), `Order Item Id`, `Discount Rate Source`, `Profit Ratio Source`, `Actual Shipping Days`, `Scheduled Shipping Days`, `Shipping Delay Days`, and raw numeric flag columns (users consume curated DAX measures instead of accidentally summing raw columns!).
   - Hidden on Dimensions: surrogate keys (`Geography Key`, `Shipping Key`), sort helper columns (`Year Month Sort`, `Year Quarter Sort`, `Shipping Mode Sort`, `Delivery Status Sort`), and `Date Key`.
5. **Sort-By Columns Configured:**
   - `DimDate[Month Name]` / `[Month Short]` → sorted by `[Month Number]`
   - `DimDate[Year Month]` → sorted by `[Year Month Sort]`
   - `DimDate[Year Quarter]` → sorted by `[Year Quarter Sort]`
   - `DimDate[Day of Week Name]` / `[Day of Week Short]` → sorted by `[Day of Week Number]`
   - `DimShipping[Shipping Mode]` → sorted by `[Shipping Mode Sort]`
   - `DimShipping[Delivery Status]` → sorted by `[Delivery Status Sort]`
6. **Data Categories for Geographic Mapping:**
   - `DimGeography[Order Country]` → `Country/Region`
   - `DimGeography[Order State]` → `State or Province`
   - `DimGeography[Order City]` → `City`
   - `DimCustomer[Customer Country]` → `Country/Region`, `[Customer State]` → `State or Province`, `[Customer Zipcode]` → `Postal Code`

---

## 5. Referential Integrity Validation Results

| Validation Check | Result | Status |
|---|---|---|
| Primary Key uniqueness (`FactOrders` + 5 Dimensions) | 100% unique (0 duplicates) | PASS |
| Foreign Key coverage (active & inactive `DimDate`) | 0 orphan keys across all 6 relationships | PASS |
| `Gross Sales` reconciliation | `$36,784,735.01` (`diff = $0.000000`) | PASS |
| `Discount Amount` reconciliation | `$3,730,378.40` (`diff = $0.000000`) | PASS |
| `Net Sales` reconciliation | `$33,054,402.38` (`diff = $0.000000`) | PASS |
| `Profit` reconciliation | `$3,966,902.97` (`diff = $0.000000`) | PASS |
| `DimGeography` surrogate key nulls | 0 | PASS |
| `DimShipping` surrogate key nulls | 0 | PASS |
