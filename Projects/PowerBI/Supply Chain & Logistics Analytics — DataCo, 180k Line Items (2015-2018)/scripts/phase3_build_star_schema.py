"""
Phase 3: DataCo Smart Supply Chain — Star Schema Builder & Integrity Checker
============================================================================
Reads data/Cleaned/DataCo_Cleaned.csv and builds normalized Star Schema
CSV tables in data/StarSchema/:
  - FactOrders.csv    (180,519 rows; grain = 1 row per Order Item Id)
  - DimDate.csv       (1,461 rows; 2015-01-01 to 2018-12-31 full calendar years)
  - DimCustomer.csv   (20,652 rows; PK = Customer Id)
  - DimProduct.csv    (118 rows; PK = Product Id)
  - DimGeography.csv  (unique destination geo tuples; PK = Geography Key)
  - DimShipping.csv   (unique mode/status/SLA tuples; PK = Shipping Key)

Verifies:
  - 100% Primary Key uniqueness on every dimension table
  - 0 orphan foreign keys on FactOrders
  - Exact financial reconciliation (< $0.000001 diff) against DataCo_Cleaned.csv
"""

from pathlib import Path
import sys
import pandas as pd
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
CLEANED_CSV = PROJECT_ROOT / "data" / "Cleaned" / "DataCo_Cleaned.csv"
STAR_DIR = PROJECT_ROOT / "data" / "StarSchema"
STAR_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    print(f"Reading cleaned dataset: {CLEANED_CSV}")
    df = pd.read_csv(CLEANED_CSV, encoding="utf-8-sig", keep_default_na=False, dtype={"Customer Zipcode": str})
    # Convert numeric columns cleanly
    int_cols = [
        "Order Item Id", "Order Id", "Is Valid Order", "Is Shipped Order",
        "Is Late Delivery", "Actual Shipping Days", "Scheduled Shipping Days",
        "Shipping Delay Days", "Quantity", "Is Profitable Item",
        "Customer Id", "Product Id", "Category Id", "Department Id",
    ]
    float_cols = [
        "Unit Price", "Gross Sales", "Discount Amount", "Net Sales", "Profit",
        "Discount Rate Source", "Profit Ratio Source", "Store Latitude", "Store Longitude",
    ]
    for c in int_cols:
        df[c] = df[c].astype(np.int64)
    for c in float_cols:
        df[c] = df[c].astype(np.float64)

    # -----------------------------------------------------------------------
    # 1. DimCustomer (PK = Customer Id)
    # -----------------------------------------------------------------------
    cust_cols = [
        "Customer Id", "Customer First Name", "Customer Last Name",
        "Customer Full Name", "Customer Segment", "Customer Street",
        "Customer City", "Customer State", "Customer Country", "Customer Zipcode",
    ]
    dim_customer = df[cust_cols].drop_duplicates(subset=["Customer Id"]).sort_values("Customer Id").reset_index(drop=True)
    # Verify strict 1:1 mapping for every attribute
    assert len(dim_customer) == df["Customer Id"].nunique(), "Customer Id not 1:1 with attributes!"
    assert df[cust_cols].drop_duplicates().shape[0] == len(dim_customer), "Conflicting attributes per Customer Id!"

    # -----------------------------------------------------------------------
    # 2. DimProduct (PK = Product Id)
    # -----------------------------------------------------------------------
    prod_cols = [
        "Product Id", "Product Name", "Category Id", "Category Name",
        "Category Display Name", "Department Id", "Department Name", "Unit Price",
    ]
    dim_product = df[prod_cols].drop_duplicates(subset=["Product Id"]).sort_values("Product Id").reset_index(drop=True)
    dim_product.rename(columns={"Unit Price": "List Price"}, inplace=True)
    assert len(dim_product) == df["Product Id"].nunique(), "Product Id not 1:1 with attributes!"
    assert df[prod_cols].drop_duplicates().shape[0] == len(dim_product), "Conflicting attributes per Product Id!"

    # -----------------------------------------------------------------------
    # 3. DimGeography (Surrogate PK = Geography Key)
    # -----------------------------------------------------------------------
    geo_cols = ["Market", "Order Region", "Order Country", "Order State", "Order City"]
    dim_geo = (
        df[geo_cols]
        .drop_duplicates()
        .sort_values(geo_cols)
        .reset_index(drop=True)
    )
    dim_geo.insert(0, "Geography Key", np.arange(1, len(dim_geo) + 1, dtype=np.int64))
    dim_geo["Geo Display Name"] = (
        dim_geo["Order City"] + ", " + dim_geo["Order State"] + ", " + dim_geo["Order Country"]
    )

    # -----------------------------------------------------------------------
    # 4. DimShipping (Surrogate PK = Shipping Key)
    # -----------------------------------------------------------------------
    ship_cols = ["Shipping Mode", "Delivery Status", "Scheduled Shipping Days"]
    dim_ship = (
        df[ship_cols]
        .drop_duplicates()
        .sort_values(["Scheduled Shipping Days", "Shipping Mode", "Delivery Status"])
        .reset_index(drop=True)
    )
    dim_ship.insert(0, "Shipping Key", np.arange(1, len(dim_ship) + 1, dtype=np.int64))
    mode_sort = {"Same Day": 1, "First Class": 2, "Second Class": 3, "Standard Class": 4}
    sla_tier = {
        "Same Day": "0-Day Express",
        "First Class": "1-Day Expedited",
        "Second Class": "2-Day Priority",
        "Standard Class": "4-Day Standard",
    }
    status_sort = {
        "Advance shipping": 1,
        "Shipping on time": 2,
        "Late delivery": 3,
        "Shipping canceled": 4,
    }
    dim_ship["Shipping Mode Sort"] = dim_ship["Shipping Mode"].map(mode_sort).astype(int)
    dim_ship["Delivery Status Sort"] = dim_ship["Delivery Status"].map(status_sort).astype(int)
    dim_ship["Shipping SLA Tier"] = dim_ship["Shipping Mode"].map(sla_tier)
    dim_ship["Is Canceled Delivery"] = (dim_ship["Delivery Status"] == "Shipping canceled").astype(int)

    # -----------------------------------------------------------------------
    # 5. DimDate (Full Calendar Years 2015-01-01 to 2018-12-31)
    # -----------------------------------------------------------------------
    dates = pd.date_range("2015-01-01", "2018-12-31", freq="D")
    dim_date = pd.DataFrame({"Date": dates})
    dim_date["Date Key"] = dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["Year"] = dim_date["Date"].dt.year
    dim_date["Quarter Number"] = dim_date["Date"].dt.quarter
    dim_date["Quarter"] = "Q" + dim_date["Quarter Number"].astype(str)
    dim_date["Year Quarter"] = dim_date["Year"].astype(str) + "-Q" + dim_date["Quarter Number"].astype(str)
    dim_date["Year Quarter Sort"] = dim_date["Year"] * 10 + dim_date["Quarter Number"]
    dim_date["Month Number"] = dim_date["Date"].dt.month
    dim_date["Month Name"] = dim_date["Date"].dt.strftime("%B")
    dim_date["Month Short"] = dim_date["Date"].dt.strftime("%b")
    dim_date["Year Month"] = dim_date["Date"].dt.strftime("%Y-%m")
    dim_date["Year Month Sort"] = dim_date["Year"] * 100 + dim_date["Month Number"]
    dim_date["Week of Year"] = dim_date["Date"].dt.isocalendar().week.astype(int)
    dim_date["Day of Month"] = dim_date["Date"].dt.day
    dim_date["Day of Week Number"] = dim_date["Date"].dt.dayofweek + 1  # Mon=1..Sun=7
    dim_date["Day of Week Name"] = dim_date["Date"].dt.strftime("%A")
    dim_date["Day of Week Short"] = dim_date["Date"].dt.strftime("%a")
    dim_date["Is Weekend"] = (dim_date["Day of Week Number"] >= 6).astype(int)
    dim_date["Has Order Data"] = (dim_date["Date"] <= pd.Timestamp("2018-01-31")).astype(int)
    dim_date["Is Full Basket Regime"] = (dim_date["Date"] <= pd.Timestamp("2017-09-30")).astype(int)
    dim_date["Date"] = dim_date["Date"].dt.strftime("%Y-%m-%d")

    # -----------------------------------------------------------------------
    # 6. FactOrders (Grain = 1 row per Order Item Id)
    # -----------------------------------------------------------------------
    fact = df.merge(
        dim_geo[["Geography Key"] + geo_cols],
        on=geo_cols,
        how="left",
        validate="many_to_one",
    ).merge(
        dim_ship[["Shipping Key"] + ship_cols],
        on=ship_cols,
        how="left",
        validate="many_to_one",
    )

    fact_cols = [
        # Primary Key
        "Order Item Id",
        # Foreign Keys
        "Order Date",
        "Shipping Date",
        "Customer Id",
        "Product Id",
        "Geography Key",
        "Shipping Key",
        # Degenerate Order Attributes
        "Order Id",
        "Order DateTime",
        "Shipping DateTime",
        "Order Status",
        "Payment Type",
        # Operational / Analytical Flags
        "Is Valid Order",
        "Is Shipped Order",
        "Is Late Delivery",
        "Is Profitable Item",
        # Order-Level Repeated Logistics Measures (aggregate at Order Id grain!)
        "Actual Shipping Days",
        "Scheduled Shipping Days",
        "Shipping Delay Days",
        # Item-Level Financial Facts (additive across rows)
        "Quantity",
        "Unit Price",
        "Gross Sales",
        "Discount Amount",
        "Net Sales",
        "Profit",
        "Discount Rate Source",
        "Profit Ratio Source",
    ]
    fact_orders = fact[fact_cols].sort_values("Order Item Id").reset_index(drop=True)

    # -----------------------------------------------------------------------
    # 7. Save All Star Schema CSVs (UTF-8 with BOM)
    # -----------------------------------------------------------------------
    tables = {
        "FactOrders.csv": fact_orders,
        "DimDate.csv": dim_date,
        "DimCustomer.csv": dim_customer,
        "DimProduct.csv": dim_product,
        "DimGeography.csv": dim_geo,
        "DimShipping.csv": dim_ship,
    }
    print("\n--- Star Schema Tables Written ---")
    for fname, tdf in tables.items():
        path = STAR_DIR / fname
        tdf.to_csv(path, index=False, encoding="utf-8-sig")
        size_mb = path.stat().st_size / (1024 * 1024)
        print(f"  {fname:18s}: {len(tdf):>7,} rows x {tdf.shape[1]:>2} cols ({size_mb:5.2f} MB)")

    # -----------------------------------------------------------------------
    # 8. Strict Referential Integrity & Reconciliation Checks
    # -----------------------------------------------------------------------
    print("\n=== REFERENTIAL INTEGRITY & RECONCILIATION ===")
    assert fact_orders["Order Item Id"].is_unique, "FactOrders PK not unique!"
    assert dim_date["Date"].is_unique, "DimDate PK not unique!"
    assert dim_customer["Customer Id"].is_unique, "DimCustomer PK not unique!"
    assert dim_product["Product Id"].is_unique, "DimProduct PK not unique!"
    assert dim_geo["Geography Key"].is_unique, "DimGeography PK not unique!"
    assert dim_ship["Shipping Key"].is_unique, "DimShipping PK not unique!"

    assert set(fact_orders["Order Date"]).issubset(set(dim_date["Date"])), "Orphan Order Date!"
    assert set(fact_orders["Shipping Date"]).issubset(set(dim_date["Date"])), "Orphan Shipping Date!"
    assert set(fact_orders["Customer Id"]).issubset(set(dim_customer["Customer Id"])), "Orphan Customer Id!"
    assert set(fact_orders["Product Id"]).issubset(set(dim_product["Product Id"])), "Orphan Product Id!"
    assert set(fact_orders["Geography Key"]).issubset(set(dim_geo["Geography Key"])), "Orphan Geography Key!"
    assert set(fact_orders["Shipping Key"]).issubset(set(dim_ship["Shipping Key"])), "Orphan Shipping Key!"
    assert fact_orders[["Geography Key", "Shipping Key"]].notna().all().all(), "Null surrogate key in FactOrders!"

    for col in ["Gross Sales", "Discount Amount", "Net Sales", "Profit"]:
        diff = abs(float(fact_orders[col].sum()) - float(df[col].sum()))
        assert diff < 0.000001, f"Financial mismatch on {col}: diff={diff}"
        print(f"  [PASS] {col:16s}: ${fact_orders[col].sum():,.2f} (diff=${diff:.6f})")

    print("  [PASS] 0 orphan keys across all 6 relationships (active & inactive)")
    print("  [PASS] 100% PK uniqueness across all 5 dimension tables + FactOrders")
    print(f"  [PASS] DimGeography rows: {len(dim_geo):,} | DimShipping rows: {len(dim_ship):,}")
    print("\nALL PHASE 3 STAR SCHEMA CHECKS PASSED!")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\n[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
