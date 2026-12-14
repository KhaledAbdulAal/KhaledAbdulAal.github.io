# Star Schema Data Model Documentation

## 1. Architecture Overview

Rather than leaving the dataset in a flat 149,116-row table, the semantic model follows a **5-table Star Schema** plus a dedicated **`_Measures`** calculation table. All relationships are **Many-to-One (`* : 1`)** with **single-direction filter propagation** from Dimensions to `FactSales`.

![Star Schema Data Model](../screenshots/data_model_star_schema.png)

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "Date -> TransactionDate (1:*)"
    DimTime ||--o{ FactSales : "TimeKey -> TimeKey (1:*)"
    DimProduct ||--o{ FactSales : "ProductID -> ProductID (1:*)"
    DimStore ||--o{ FactSales : "StoreID -> StoreID (1:*)"

    FactSales {
        int TransactionID PK
        date TransactionDate FK "Hidden"
        time TransactionTime
        int TimeKey FK "Hidden"
        int StoreID FK "Hidden"
        int ProductID FK "Hidden"
        int TransactionQty
        decimal UnitPrice
        decimal Revenue
    }
    DimDate {
        date Date PK "Official Date Table"
        int Year
        string Quarter
        string MonthName "Sorted by MonthNumber"
        string YearMonth "Sorted by YearMonthSort"
        string DayName "Sorted by DayNumber"
        string WeekdayWeekend
    }
    DimTime {
        int TimeKey PK "Hidden"
        time TimeValue
        int Hour
        string HourLabel "Sorted by Hour"
        string Hour24Label "Sorted by Hour"
        string TimePeriod "Morning/Afternoon/Evening"
    }
    DimProduct {
        int ProductID PK "Hidden"
        string ProductCategory "Hierarchy L1"
        string ProductType "Hierarchy L2"
        string ProductDetail "Hierarchy L3"
    }
    DimStore {
        int StoreID PK "Hidden"
        string StoreLocation
        string City
        string State
        string OperatingHours
    }
```

---

## 2. Table Purposes & Grain

| Table | Role | Row Count | Grain & Purpose |
| :--- | :--- | :---: | :--- |
| **`FactSales`** | Fact | `149,116` | One row per POS transaction line item (`TransactionID`). Stores additive numeric facts (`TransactionQty`, `Revenue`), point-in-time `UnitPrice`, and hidden foreign keys (`TransactionDate`, `TimeKey`, `StoreID`, `ProductID`). |
| **`DimDate`** | Dimension (Official Date Table) | `181` | One row per calendar day (`2023-01-01` to `2023-06-30`). Marked as Official Date Table (`dataCategory: Time`, key `Date`) to power DAX time-intelligence functions (`DATEADD`, `TOTALMTD`). |
| **`DimTime`** | Dimension | `1,440` | One row per minute of the day (`00:00` to `23:59`). Enables hourly heatmaps, daypart slicing (`Morning`, `Afternoon`, `Evening`), and clean 12h/24h sorting without bloating `FactSales`. |
| **`DimProduct`** | Dimension | `80` | One row per unique `ProductID`. Exposes the 3-level **`Product Hierarchy`** (`ProductCategory` → `ProductType` → `ProductDetail`) for drill-down visuals across 9 categories and 29 product types. |
| **`DimStore`** | Dimension | `3` | One row per NYC store (`3 = Astoria`, `5 = Lower Manhattan`, `8 = Hell's Kitchen`), including `City`, `State`, and observed `OperatingHours`. |
| **`_Measures`** | Measures Table | `0` (Measure container) | Dedicated measure-only table organizing all `34` DAX measures into 5 display folders (`01 Core KPIs`, `02 Time Intelligence`, `03 Product Analysis`, `04 Store Analysis`, `05 Dynamic Titles & Formatting`). |

---

## 3. Relationships & Modeling Best Practices

| Relationship | From (`*`) | To (`1`) | Cardinality | Cross-Filter | Purpose |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `FactSales_DimDate` | `FactSales[TransactionDate]` | `DimDate[Date]` | Many-to-One | Single (`DimDate → FactSales`) | Calendar & MoM / MTD / Running Total time intelligence |
| `FactSales_DimTime` | `FactSales[TimeKey]` | `DimTime[TimeKey]` | Many-to-One | Single (`DimTime → FactSales`) | Intraday hourly & Morning/Afternoon/Evening analysis |
| `FactSales_DimProduct` | `FactSales[ProductID]` | `DimProduct[ProductID]` | Many-to-One | Single (`DimProduct → FactSales`) | Category, Type, and SKU drill-down & contribution % |
| `FactSales_DimStore` | `FactSales[StoreID]` | `DimStore[StoreID]` | Many-to-One | Single (`DimStore → FactSales`) | Store comparison, ranking, and drill-through filtering |

### Key Design Decisions
1. **Why `UnitPrice` Lives in `FactSales` (Not `DimProduct`):** Audit revealed `15` `ProductID`s have multiple prices across stores or promo periods (e.g., Lower Manhattan bakery surcharges and `Organic Decaf Blend` priced between `$12.00` and `$28.00`). Keeping `UnitPrice` on the fact row preserves exact POS revenue without creating slowly changing dimension complexity.
2. **Hidden Technical Columns (`isHidden = true`):** All foreign keys on `FactSales` (`TransactionDate`, `TimeKey`, `StoreID`, `ProductID`), surrogate/integer PKs on dimensions (`TimeKey`, `ProductID`, `StoreID`), and numeric sort keys (`QuarterNumber`, `MonthNumber`, `YearMonthSort`, `DayNumber`, `IsWeekend`, `TimePeriodSort`, `IsOperatingHour`) are hidden from Report View so report authors always slice using human-readable dimension attributes.
3. **Explicit `SortByColumn` Configuration:**
   - `DimDate[MonthName]` & `DimDate[MonthShort]` → sorted by `MonthNumber`
   - `DimDate[DayName]` & `DimDate[DayShort]` → sorted by `DayNumber` (`1=Mon`..`7=Sun`)
   - `DimDate[YearMonth]` → sorted by `YearMonthSort`
   - `DimDate[Quarter]` → sorted by `QuarterNumber`
   - `DimTime[HourLabel]` & `DimTime[Hour24Label]` → sorted by `Hour`
   - `DimTime[TimePeriod]` → sorted by `TimePeriodSort`
4. **No Bidirectional Relationships:** Eliminates filter ambiguity and keeps VertiPaq query plans fast and deterministic.
