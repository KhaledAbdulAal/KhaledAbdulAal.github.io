"""
Phase 2: DataCo Smart Supply Chain - Data Cleaning & Validation Script
=====================================================================
Reads raw DataCoSupplyChainDataset.csv (Windows-1252 / latin1 encoding),
applies documented cleaning & standardization rules matching the Power Query M
script (01_DataCo_Cleaning.pq) identically, saves DataCo_Cleaned.csv (UTF-8
with BOM), and runs strict reconciliation & data-quality assertions.
"""

from pathlib import Path
import re
import sys
import pandas as pd
import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent

RAW_CSV = WORKSPACE_ROOT / "DataCoSupplyChainDataset.csv"
COUNTRY_MAP_CSV = PROJECT_ROOT / "data" / "Country_Name_Mapping.csv"
OUTPUT_CSV = PROJECT_ROOT / "data" / "Cleaned" / "DataCo_Cleaned.csv"
OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)


def normalize_whitespace(series: pd.Series) -> pd.Series:
    """Trim leading/trailing whitespace and collapse repeated internal spaces."""
    return (
        series.astype("string")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def main() -> None:
    print(f"Reading raw dataset: {RAW_CSV}")
    raw = pd.read_csv(RAW_CSV, encoding="latin1", low_memory=False)
    print(f"Raw shape: {raw.shape[0]:,} rows x {raw.shape[1]} columns")

    # Capture raw reconciliation baselines before any transformations
    raw_rows = len(raw)
    raw_orders = raw["Order Id"].nunique()
    raw_items = raw["Order Item Id"].nunique()
    raw_gross_sales = float(raw["Sales"].sum())
    raw_discount = float(raw["Order Item Discount"].sum())
    raw_net_sales = float(raw["Order Item Total"].sum())
    raw_profit = float(raw["Order Profit Per Order"].sum())
    raw_exact_dupes = int(raw.duplicated().sum())

    print("\n--- Pre-Clean Baseline ---")
    print(f"Exact duplicate rows : {raw_exact_dupes}")
    print(f"Unique Order Item Id : {raw_items:,}")
    print(f"Unique Order Id      : {raw_orders:,}")
    print(f"Gross Sales          : ${raw_gross_sales:,.2f}")
    print(f"Discount Amount      : ${raw_discount:,.2f}")
    print(f"Net Sales            : ${raw_net_sales:,.2f}")
    print(f"Profit               : ${raw_profit:,.2f}")

    df = raw.copy()

    # -----------------------------------------------------------------------
    # 1. Verify & Drop 12 Duplicate / Empty / Constant / Sparse Columns
    # -----------------------------------------------------------------------
    duplicate_pairs = [
        ("Benefit per order", "Order Profit Per Order"),
        ("Sales per customer", "Order Item Total"),
        ("Order Customer Id", "Customer Id"),
        ("Order Item Cardprod Id", "Product Card Id"),
        ("Product Category Id", "Category Id"),
        ("Order Item Product Price", "Product Price"),
    ]
    for drop_col, keep_col in duplicate_pairs:
        max_diff = (df[drop_col] - df[keep_col]).abs().max()
        assert max_diff == 0.0, f"Pair {drop_col} vs {keep_col} differs by {max_diff}!"

    assert df["Product Description"].isna().all(), "Product Description not 100% null"
    assert df["Customer Email"].nunique() == 1, "Customer Email not constant"
    assert df["Customer Password"].nunique() == 1, "Customer Password not constant"
    assert df["Product Status"].nunique() == 1, "Product Status not constant"

    cols_to_drop = [
        # 6 exact duplicate columns
        "Benefit per order",
        "Sales per customer",
        "Order Customer Id",
        "Order Item Cardprod Id",
        "Product Category Id",
        "Order Item Product Price",
        # 4 empty / constant / masked PII columns
        "Product Description",
        "Customer Email",
        "Customer Password",
        "Product Status",
        # 2 sparse / low-utility columns
        "Order Zipcode",
        "Product Image",
    ]
    df.drop(columns=cols_to_drop, inplace=True)
    print(f"\nDropped {len(cols_to_drop)} columns. Remaining columns: {df.shape[1]}")

    # -----------------------------------------------------------------------
    # 2. Fix 3 Shifted Customer Address Records (IDs: 14577, 17171, 14046)
    # -----------------------------------------------------------------------
    shifted_mask = df["Customer Id"].isin([14577, 17171, 14046]) & df["Customer Zipcode"].isna()
    shifted_rows = int(shifted_mask.sum())
    print(f"Fixing {shifted_rows} shifted customer address rows (3 unique customers: 14577, 17171, 14046)")
    if shifted_rows > 0:
        old_street = df.loc[shifted_mask, "Customer Street"].copy()
        old_city = df.loc[shifted_mask, "Customer City"].copy()
        old_state = df.loc[shifted_mask, "Customer State"].copy()

        df.loc[shifted_mask, "Customer Zipcode"] = old_state.astype(float)
        df.loc[shifted_mask, "Customer State"] = old_city
        df.loc[shifted_mask, "Customer City"] = old_street
        df.loc[shifted_mask, "Customer Street"] = "Unknown"

    # Format Customer Zipcode as 5-character zero-padded string
    assert df["Customer Zipcode"].notna().all(), "Unexpected nulls in Customer Zipcode after fix!"
    df["Customer Zipcode"] = (
        df["Customer Zipcode"].round().astype("Int64").astype(str).str.zfill(5)
    )

    # -----------------------------------------------------------------------
    # 3. Handle 8 Missing Customer Lname Values (Retain All Rows)
    # -----------------------------------------------------------------------
    lname_nulls = int(df["Customer Lname"].isna().sum())
    print(f"Replacing {lname_nulls} missing Customer Lname values with empty string ''")
    df["Customer Lname"] = df["Customer Lname"].fillna("")

    # -----------------------------------------------------------------------
    # 4. Whitespace & String Normalization Across All Text Columns
    # -----------------------------------------------------------------------
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    # Exclude date text columns prior to parsing (we parse them right after)
    date_raw_cols = ["order date (DateOrders)", "shipping date (DateOrders)"]
    ws_fixed_summary = {}
    for col in text_cols:
        if col in date_raw_cols:
            continue
        before = df[col].astype("string")
        after = normalize_whitespace(before)
        changed = int((before.fillna("") != after.fillna("")).sum())
        if changed > 0:
            ws_fixed_summary[col] = changed
        df[col] = after
    print(f"Whitespace normalized (rows changed per column): {ws_fixed_summary}")

    # -----------------------------------------------------------------------
    # 5. Standardize Country Names (Spanish -> English)
    # -----------------------------------------------------------------------
    cust_country_fixes = int((df["Customer Country"] == "EE. UU.").sum())
    df["Customer Country"] = df["Customer Country"].replace({"EE. UU.": "United States"})
    print(f"Customer Country 'EE. UU.' -> 'United States': {cust_country_fixes:,} rows")

    country_map_df = pd.read_csv(COUNTRY_MAP_CSV, encoding="utf-8")
    assert len(country_map_df) == 164, f"Expected 164 rows in country map, got {len(country_map_df)}"
    assert country_map_df["Spanish_Country"].is_unique, "Duplicate Spanish_Country in map!"
    assert country_map_df["English_Country"].is_unique, "Collision / duplicate English_Country in map!"
    country_map = dict(zip(country_map_df["Spanish_Country"], country_map_df["English_Country"]))

    raw_countries = set(df["Order Country"].dropna().unique())
    unmapped = sorted(raw_countries - set(country_map.keys()))
    assert len(unmapped) == 0, f"Unmapped Order Country values found: {unmapped}"

    df["Order Country"] = df["Order Country"].map(country_map)
    assert df["Order Country"].notna().all(), "Null introduced in Order Country mapping!"
    assert df["Order Country"].nunique() == 164, (
        f"Expected 164 unique English Order Countries, got {df['Order Country'].nunique()}"
    )
    print("Order Country mapped cleanly: 164/164 Spanish -> English (0 collisions, 0 unmapped)")

    # -----------------------------------------------------------------------
    # 6. Disambiguate Duplicate Category Name ('Electronics' in IDs 13 & 37)
    # -----------------------------------------------------------------------
    df["Category Display Name"] = np.where(
        df["Category Id"] == 13,
        "Electronics (Footwear)",
        np.where(
            df["Category Id"] == 37,
            "Electronics (Outdoors)",
            df["Category Name"].astype(str),
        ),
    )

    # -----------------------------------------------------------------------
    # 7. Parse Date / Timestamp Columns
    # -----------------------------------------------------------------------
    df["Order DateTime"] = pd.to_datetime(df["order date (DateOrders)"], format="%m/%d/%Y %H:%M")
    df["Shipping DateTime"] = pd.to_datetime(df["shipping date (DateOrders)"], format="%m/%d/%Y %H:%M")
    df["Order Date"] = df["Order DateTime"].dt.strftime("%Y-%m-%d")
    df["Shipping Date"] = df["Shipping DateTime"].dt.strftime("%Y-%m-%d")
    df.drop(columns=date_raw_cols, inplace=True)

    # -----------------------------------------------------------------------
    # 8. Rename Columns to Clean Business Names
    # -----------------------------------------------------------------------
    rename_map = {
        "Type": "Payment Type",
        "Late_delivery_risk": "Is Late Delivery",
        "Days for shipping (real)": "Actual Shipping Days",
        "Days for shipment (scheduled)": "Scheduled Shipping Days",
        "Product Card Id": "Product Id",
        "Order Item Quantity": "Quantity",
        "Product Price": "Unit Price",
        "Sales": "Gross Sales",
        "Order Item Discount": "Discount Amount",
        "Order Item Total": "Net Sales",
        "Order Profit Per Order": "Profit",
        "Order Item Discount Rate": "Discount Rate Source",
        "Order Item Profit Ratio": "Profit Ratio Source",
        "Customer Fname": "Customer First Name",
        "Customer Lname": "Customer Last Name",
        "Latitude": "Store Latitude",
        "Longitude": "Store Longitude",
    }
    df.rename(columns=rename_map, inplace=True)

    # -----------------------------------------------------------------------
    # 9. Add Minimal, Justified Derived Columns
    # -----------------------------------------------------------------------
    df["Customer Full Name"] = (
        df["Customer First Name"].astype(str) + " " + df["Customer Last Name"].astype(str)
    ).str.strip()
    df["Shipping Delay Days"] = df["Actual Shipping Days"] - df["Scheduled Shipping Days"]
    df["Is Valid Order"] = np.where(
        df["Order Status"].isin(["CANCELED", "SUSPECTED_FRAUD"]), 0, 1
    ).astype(int)
    df["Is Shipped Order"] = np.where(
        df["Delivery Status"] == "Shipping canceled", 0, 1
    ).astype(int)
    df["Is Profitable Item"] = np.where(df["Profit"] > 0, 1, 0).astype(int)

    # Round monetary columns to 2 decimal places ONLY for display? No — preserve
    # exact source precision (rounded to 6 decimals removes IEEE float noise while
    # reconciling strictly within <$0.01). Wait: check float32-like artifacts in raw CSV!
    # Keep original precision as read by pandas so Python and Power BI match identically.

    # Final column ordering (logical business groups)
    ordered_cols = [
        # Keys & Order Identifiers
        "Order Item Id",
        "Order Id",
        "Order DateTime",
        "Order Date",
        "Shipping DateTime",
        "Shipping Date",
        "Payment Type",
        "Order Status",
        "Is Valid Order",
        # Shipping & Delivery Performance
        "Shipping Mode",
        "Delivery Status",
        "Is Shipped Order",
        "Is Late Delivery",
        "Actual Shipping Days",
        "Scheduled Shipping Days",
        "Shipping Delay Days",
        # Financial Measures (Item-Level Grain)
        "Quantity",
        "Unit Price",
        "Gross Sales",
        "Discount Amount",
        "Net Sales",
        "Profit",
        "Discount Rate Source",
        "Profit Ratio Source",
        "Is Profitable Item",
        # Customer Attributes
        "Customer Id",
        "Customer First Name",
        "Customer Last Name",
        "Customer Full Name",
        "Customer Segment",
        "Customer Street",
        "Customer City",
        "Customer State",
        "Customer Country",
        "Customer Zipcode",
        # Product & Hierarchy Attributes
        "Product Id",
        "Product Name",
        "Category Id",
        "Category Name",
        "Category Display Name",
        "Department Id",
        "Department Name",
        # Order Destination Geography
        "Market",
        "Order Region",
        "Order Country",
        "Order State",
        "Order City",
        # Store Geo (retained for auditability; documented noise caveat)
        "Store Latitude",
        "Store Longitude",
    ]
    assert set(ordered_cols) == set(df.columns), (
        f"Column mismatch! Extra: {set(df.columns)-set(ordered_cols)}, "
        f"Missing: {set(ordered_cols)-set(df.columns)}"
    )
    df = df[ordered_cols]

    # Format timestamps cleanly as ISO strings for cross-tool consistency
    df["Order DateTime"] = df["Order DateTime"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df["Shipping DateTime"] = df["Shipping DateTime"].dt.strftime("%Y-%m-%d %H:%M:%S")

    # -----------------------------------------------------------------------
    # 10. Save Cleaned Dataset (UTF-8 with BOM)
    # -----------------------------------------------------------------------
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\nSaved cleaned dataset: {OUTPUT_CSV}")
    print(f"Cleaned shape: {df.shape[0]:,} rows x {df.shape[1]} columns")

    # -----------------------------------------------------------------------
    # 11. Strict Validation & Reconciliation Suite
    # -----------------------------------------------------------------------
    print("\n=== RUNNING VALIDATION ASSERTIONS ===")

    # Row & key counts
    assert len(df) == 180519, f"Row count mismatch: {len(df)}"
    assert df["Order Item Id"].nunique() == 180519, "Duplicate Order Item Id!"
    assert df["Order Id"].nunique() == 65752, "Order Id count mismatch!"
    assert df["Customer Id"].nunique() == 20652, "Customer Id count mismatch!"
    assert df["Product Id"].nunique() == 118, "Product Id count mismatch!"
    assert df["Category Id"].nunique() == 51, "Category Id count mismatch!"
    assert df["Category Display Name"].nunique() == 51, "Category Display Name not unique!"

    # Financial reconciliation (< $0.01 tolerance)
    checks = [
        ("Gross Sales", float(df["Gross Sales"].sum()), raw_gross_sales),
        ("Discount Amount", float(df["Discount Amount"].sum()), raw_discount),
        ("Net Sales", float(df["Net Sales"].sum()), raw_net_sales),
        ("Profit", float(df["Profit"].sum()), raw_profit),
    ]
    for name, clean_val, raw_val in checks:
        diff = abs(clean_val - raw_val)
        assert diff < 0.01, f"{name} reconciliation failed! diff={diff}"
        print(f"  [PASS] {name:16s}: ${clean_val:,.2f} (diff=${diff:.6f})")

    # Null check (re-read Customer Last Name carefully; pandas converts "" to NaN on read unless keep_default_na=False)
    null_counts = df.isna().sum()
    bad_nulls = null_counts[null_counts > 0]
    assert len(bad_nulls) == 0, f"Unexpected nulls found: {bad_nulls.to_dict()}"
    print("  [PASS] Null check: 0 NaN/null values across all 49 columns (8 missing last names stored as '')")

    # Whitespace check on all string columns
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    ws_issues = {}
    for col in str_cols:
        s = df[col].astype(str)
        bad_lt = int((s != s.str.strip()).sum())
        bad_dbl = int(s.str.contains("  ", regex=False).sum())
        if bad_lt > 0 or bad_dbl > 0:
            ws_issues[col] = (bad_lt, bad_dbl)
    assert len(ws_issues) == 0, f"Whitespace issues remain: {ws_issues}"
    print("  [PASS] Whitespace check: 0 leading/trailing/double spaces in all text columns")

    # Customer State & Zipcode checks
    state_ok = (df["Customer State"].str.len() == 2) & (df["Customer State"].str.isalpha())
    assert state_ok.all(), f"Invalid Customer State values: {df.loc[~state_ok, 'Customer State'].unique()}"
    zip_ok = (df["Customer Zipcode"].str.len() == 5) & (df["Customer Zipcode"].str.isdigit())
    assert zip_ok.all(), f"Invalid Customer Zipcode values: {df.loc[~zip_ok, 'Customer Zipcode'].unique()[:10]}"
    print("  [PASS] Customer State (all 2-letter alpha) & Zipcode (all 5-digit text)")

    # Country checks
    assert set(df["Customer Country"].unique()) == {"United States", "Puerto Rico"}
    assert df["Order Country"].nunique() == 164
    print("  [PASS] Country check: Customer Country (2 clean English), Order Country (164 clean English)")

    # Valid Order vs Shipped Order consistency
    valid_eq_shipped = (df["Is Valid Order"] == df["Is Shipped Order"]).all()
    assert valid_eq_shipped, "Is Valid Order != Is Shipped Order on some rows!"
    valid_items = int((df["Is Valid Order"] == 1).sum())
    canceled_items = int((df["Is Valid Order"] == 0).sum())
    assert valid_items == 172765 and canceled_items == 7754, (
        f"Unexpected valid/canceled split: {valid_items} / {canceled_items}"
    )
    print(f"  [PASS] Is Valid Order == Is Shipped Order on 100% of rows ({valid_items:,} valid / {canceled_items:,} canceled+fraud)")

    # Date logic verification
    odt = pd.to_datetime(df["Order Date"])
    sdt = pd.to_datetime(df["Shipping Date"])
    assert (sdt >= odt).all(), "Shipping Date < Order Date found!"
    day_diff = (sdt - odt).dt.days
    assert (day_diff == df["Actual Shipping Days"]).all(), "Date diff != Actual Shipping Days!"
    print("  [PASS] Date logic: Shipping Date >= Order Date & exact match with Actual Shipping Days (100%)")

    # Profitable items summary
    prof_items = int((df["Is Profitable Item"] == 1).sum())
    neg_items = int((df["Profit"] < 0).sum())
    zero_items = int((df["Profit"] == 0).sum())
    print(f"\n--- Informational Summary (No Rows Dropped) ---")
    print(f"Profitable items (>0)   : {prof_items:,} ({prof_items/len(df)*100:.2f}%)")
    print(f"Break-even items (=0)   : {zero_items:,} ({zero_items/len(df)*100:.2f}%)")
    print(f"Loss-making items (<0)  : {neg_items:,} ({neg_items/len(df)*100:.2f}%)")
    print(f"Order Date range        : {df['Order Date'].min()} to {df['Order Date'].max()}")
    print(f"Shipping Date range     : {df['Shipping Date'].min()} to {df['Shipping Date'].max()}")
    print("\nALL PHASE 2 VALIDATION CHECKS PASSED!")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\n[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
