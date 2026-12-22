# Power BI Project Setup & Usage Guide

**Project File:** [`Supply_Chain_Analytics.pbip`](Supply_Chain_Analytics.pbip)  
**Enterprise Theme:** [`SupplyChainEnterpriseTheme.json`](SupplyChainEnterpriseTheme.json)  
**Semantic Model:** TMDL Star Schema (7 tables, 6 relationships, **69 DAX measures**)  
**Report Pages:** **5 pre-built PBIR pages with 72 live visuals** (KPI cards, charts, tables, matrices, map, slicers & page navigator)  
**Target Deliverable:** `powerbi/Supply_Chain_Analytics.pbix`

> **Why `.pbip` + TMDL + PBIR?**  
> Compiled binary `.pbix` files require Power BI Desktop's local VertiPaq engine. This repository ships the full **Microsoft-standard Power BI Project (`.pbip`)** containing the complete TMDL data model, relationships, hidden columns, sort-by settings, marked Date table, all 69 DAX measures, enterprise JSON theme, and **all 5 populated report pages (`visual.json` definitions)**. Opening the `.pbip` in Power BI Desktop loads both the model and all 72 visuals immediately so you can refresh and click **File → Save As → `Supply_Chain_Analytics.pbix`**.

---

## Step 1: Open in Power BI Desktop (One-Time Preview Setting)
1. Open **Power BI Desktop** (latest 2024+ release recommended).
2. Go to **File → Options and settings → Options → Preview features**.
3. Enable **Power BI Project (.pbip) save option**, **Store semantic model using TMDL format**, and **Store reports using enhanced metadata format (PBIR)**. Restart Power BI Desktop if prompted.
4. Double-click **`Supply_Chain_Analytics.pbip`** to open (close & reopen if it was already open before visuals were generated).

## Step 2: Verify Data Path & Refresh
1. Go to **Home → Transform data → Edit parameters**.
2. Confirm `pStarSchemaPath` points to your local `Supply-Chain-Logistics-Analytics\Dataset\StarSchema` folder (no trailing backslash).
3. Click **OK → Close & Apply** (or **Home → Refresh**) to load all 6 Star Schema tables (`FactOrders`: 180,519 rows; `DimDate`: 1,461 rows; `DimCustomer`: 20,652 rows; `DimProduct`: 118 rows; `DimGeography`: 3,772 rows; `DimShipping`: 12 rows) plus `_Measures`.
4. Confirm **`DimDate`** is marked as Date Table (**Table tools → Mark as date table → `Date`**).

## Step 3: Verify the 6 Anchor KPIs on Page 1
All 5 pages load pre-populated with visuals. Check these 6 verified numbers immediately after refresh:
- `Total Net Sales` = **`$33,054,402.38`** (`$33.05M`)
- `Total Profit` = **`$3,966,902.97`** (`$3.97M`)
- `Profit Margin %` = **`12.00%`**
- `Total Orders` = **`65,752`** (`Valid Orders` = **`62,897`**)
- `Late Delivery Rate %` = **`57.31%`**
- `Total Customers` = **`20,652`**

## Step 4: Pre-Built Pages Included (72 Visuals Total)

Each page includes a navy title header, interactive **Page Navigator**, and 4 dropdown slicers (`Year`, `Market`, `Category`, `Shipping Mode`).

| Page | Tab Name | Visuals | Pre-Built Visual Breakdown |
|---|---|---:|---|
| 1 | `Executive Overview` | 15 | 5 KPI cards · Monthly Net Sales & Profit combo chart · Net Sales by Market bar · Top 10 Categories by Profit bar · Market Performance Summary table |
| 2 | `Shipping & Logistics` | 15 | 5 Ops KPI cards · Late Delivery Rate % by Mode column · Scheduled SLA vs. Actual Shipping Days column · Monthly Late Delivery % line · Region × Shipping Mode matrix |
| 3 | `Product & Profitability` | 14 | 4 KPI cards · Top 10 Products by Net Sales bar · Top 10 Products by Profit bar · Product Revenue vs. Margin % scatter · Loss-Making Products table |
| 4 | `Customer Analytics` | 14 | 4 KPI cards · Net Sales & Profit by Segment column · Top 10 Customer States bar · Top 10 Customers table · Segment Purchasing Behavior table |
| 5 | `Regional Performance` | 14 | 4 KPI cards · Top 10 Regions by Net Sales bar · Global Net Sales by Country map · Market × Quarter Wave Audit matrix · Regional Performance Scorecard table |

### Quick Troubleshooting & Optional Polish
- **Map visual blank / disabled?** Enable **Use Map and Filled Map visuals** under **File → Options and settings → Options → Security** and ensure internet access is enabled for Bing geocoding (`DimGeography[Order Country]`, not `Store Latitude/Longitude`).
- **Sync slicers across pages:** In Desktop, go to **View → Sync slicers** and toggle sync on the 4 top dropdown slicers if you want filter selections to carry across tabs.
- **Optional advanced polish:** Add a **Decomposition Tree** on Page 2, **Conditional Formatting** using `_Measures[Late Rate Status Color]`, or a **Dynamic Title** bound to `_Measures[Dynamic Executive Title]`.

## Step 5: Save as `.pbix`
Go to **File → Save As → `Supply_Chain_Analytics.pbix`** inside `Supply-Chain-Logistics-Analytics/powerbi/`.
