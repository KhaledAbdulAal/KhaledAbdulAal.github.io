# DAX Measures Documentation

All `34` analytical measures reside in the dedicated **`_Measures`** table (defined in [powerbi/dax/all_measures.dax](../powerbi/dax/all_measures.dax) and embedded in both the `.pbip` TMDL model and `.pbit` template). Measures use `VAR`/`RETURN` blocks and `DIVIDE()` for safe division and readability, and no unnecessary calculated columns were added where measures suffice.

---

## 1. Core KPIs (`01 Core KPIs`)

| Measure | DAX Expression | Full-Period Value | Business Meaning |
| :--- | :--- | :---: | :--- |
| **Total Revenue** | `SUM( FactSales[Revenue] )` | **`$698,812.33`** | Total top-line sales revenue across active filters. |
| **Total Transactions** | `COUNTROWS( FactSales )` | **`149,116`** | Total POS transaction line items completed. |
| **Total Quantity Sold** | `SUM( FactSales[TransactionQty] )` | **`214,470`** | Total units sold across all categories. |
| **Average Transaction Value** | `DIVIDE( [Total Revenue], [Total Transactions], 0 )` | **`$4.69`** | Average revenue per POS transaction line. |
| **Average Items per Transaction** | `DIVIDE( [Total Quantity Sold], [Total Transactions], 0 )` | **`1.44`** | Average basket unit count per transaction line. |
| **Average Selling Price** | `DIVIDE( [Total Revenue], [Total Quantity Sold], 0 )` | **`$3.26`** | Volume-weighted average price per unit sold. |
| **Active Days** | `CALCULATE( DISTINCTCOUNT( FactSales[TransactionDate] ) )` | **`181`** | Number of operating days with sales in current filter context. |
| **Average Daily Revenue** | `DIVIDE( [Total Revenue], [Active Days], 0 )` | **`$3,860.84`** | Revenue normalized per day (essential for comparing 28-day Feb vs 31-day Jan/Mar, or 130 Weekdays vs 51 Weekend days). |
| **Average Daily Transactions** | `DIVIDE( [Total Transactions], [Active Days], 0 )` | **`823.8`** | Transaction volume normalized per active day. |

---

## 2. Time Intelligence (`02 Time Intelligence`)

All time-intelligence measures leverage the official Date Table **`DimDate[Date]`**.

```dax
Previous Month Revenue =
CALCULATE( [Total Revenue], DATEADD( DimDate[Date], -1, MONTH ) )

MoM Revenue Change =
VAR CurrentRev = [Total Revenue]
VAR PrevRev = [Previous Month Revenue]
RETURN
IF( NOT ISBLANK( CurrentRev ) && NOT ISBLANK( PrevRev ), CurrentRev - PrevRev )

MoM Revenue Growth % =
VAR CurrentRev = [Total Revenue]
VAR PrevRev = [Previous Month Revenue]
RETURN
IF( NOT ISBLANK( CurrentRev ) && NOT ISBLANK( PrevRev ) && PrevRev <> 0,
    DIVIDE( CurrentRev - PrevRev, PrevRev ) )

Previous Month Transactions =
CALCULATE( [Total Transactions], DATEADD( DimDate[Date], -1, MONTH ) )

MoM Transactions Growth % =
VAR CurrentTx = [Total Transactions]
VAR PrevTx = [Previous Month Transactions]
RETURN
IF( NOT ISBLANK( CurrentTx ) && NOT ISBLANK( PrevTx ) && PrevTx <> 0,
    DIVIDE( CurrentTx - PrevTx, PrevTx ) )

Month-to-Date Revenue =
TOTALMTD( [Total Revenue], DimDate[Date] )

Running Total Revenue =
VAR MaxDate = MAX( DimDate[Date] )
RETURN
CALCULATE(
    [Total Revenue],
    FILTER( ALLSELECTED( DimDate[Date] ), DimDate[Date] <= MaxDate )
)
```

- **Verified June 2023 Values:** `Previous Month Revenue` = `$156,727.76`, `MoM Revenue Change` = `+$9,758.12`, `MoM Revenue Growth %` = `+6.23%`, `MoM Transactions Growth %` = `+5.44%`, `Running Total Revenue` = `$698,812.33`.

---

## 3. Product Analysis (`03 Product Analysis`)

```dax
Product Revenue = CALCULATE( [Total Revenue] )

Product Quantity = CALCULATE( [Total Quantity Sold] )

Product Revenue Contribution % =
DIVIDE( [Total Revenue], CALCULATE( [Total Revenue], ALLSELECTED( DimProduct ) ), 0 )

Product Quantity Contribution % =
DIVIDE( [Total Quantity Sold], CALCULATE( [Total Quantity Sold], ALLSELECTED( DimProduct ) ), 0 )

Product Revenue Rank =
IF( HASONEVALUE( DimProduct[ProductDetail] ),
    RANKX( ALLSELECTED( DimProduct[ProductDetail] ), [Total Revenue], , DESC, Dense ) )

Product Quantity Rank =
IF( HASONEVALUE( DimProduct[ProductDetail] ),
    RANKX( ALLSELECTED( DimProduct[ProductDetail] ), [Total Quantity Sold], , DESC, Dense ) )
```

- Using `ALLSELECTED( DimProduct )` ensures that when a user filters to a specific Store or Month, contribution percentages dynamically re-base to 100% of the selected product scope.

---

## 4. Store Analysis (`04 Store Analysis`)

```dax
Store Revenue = CALCULATE( [Total Revenue] )

Store Transactions = CALCULATE( [Total Transactions] )

Store Revenue Contribution % =
DIVIDE( [Total Revenue], CALCULATE( [Total Revenue], ALLSELECTED( DimStore ) ), 0 )

Average Revenue per Transaction by Store =
CALCULATE( [Average Transaction Value] )

Store Revenue Rank =
IF( HASONEVALUE( DimStore[StoreLocation] ),
    RANKX( ALLSELECTED( DimStore[StoreLocation] ), [Total Revenue], , DESC, Dense ) )
```

---

## 5. Dynamic Titles & Conditional Formatting (`05 Dynamic Titles & Formatting`)

| Measure | Purpose |
| :--- | :--- |
| **`Dynamic Executive Title`** | Concatenates active `DimStore[StoreLocation]` and `DimDate[MonthName]` filters into the Page 1 banner. |
| **`Dynamic Time Title`** | Displays active store filter and live transaction count in Page 2's header. |
| **`Dynamic Product Title`** | Shows selected `ProductCategory` or `"All 9 Categories (80 SKUs)"` on Page 3. |
| **`Dynamic Store Title`** | Dynamically names the top-revenue store via `MAXX( TOPN( 1, ... ) )` on Page 4. |
| **`MoM Growth Color`** | Returns `#2E7D32` (green) for positive MoM growth and `#B71C1C` (red) for negative growth. |
| **`MoM Growth Indicator`** | Formats KPI delta callouts with directional arrows (`▲ +6.2%` / `▼ -6.8%`). |
| **`Peak Hour Highlight Color`** | Highlights the #1 peak revenue hour in Caramel (`#C68E4F`) vs Espresso (`#5C4033`) dynamically under any slicer selection. |
