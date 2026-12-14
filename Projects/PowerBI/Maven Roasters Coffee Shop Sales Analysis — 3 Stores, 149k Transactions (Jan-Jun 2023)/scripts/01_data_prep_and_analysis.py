"""
Step 1: Data Preparation, Data Quality Audit, Star Schema Export & Analytical Profiling
for Maven Roasters Coffee Shop Sales (Jan 2023 - Jun 2023).
"""

import json
import os
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import xlsxwriter

ROOT = Path(__file__).resolve().parent.parent
RAW_XLSX = ROOT / "Coffee Shop Sales.xlsx"
CLEAN_DIR = ROOT / "data" / "cleaned"
DATA_DIR = ROOT / "data"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def load_raw_excel(path: Path) -> pd.DataFrame:
    """Stream-parse Coffee Shop Sales.xlsx without openpyxl."""
    with zipfile.ZipFile(path, "r") as z:
        sst = []
        with z.open("xl/sharedStrings.xml") as f:
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag == NS + "si":
                    sst.append("".join(t.text or "" for t in el.iter(NS + "t")))
                    el.clear()

        rows = []
        with z.open("xl/worksheets/sheet1.xml") as f:
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag == NS + "row":
                    row = []
                    for c in el:
                        t = c.attrib.get("t")
                        v = c.find(NS + "v")
                        val = v.text if v is not None else None
                        if t == "s" and val is not None:
                            val = sst[int(val)]
                        row.append(val)
                    rows.append(row)
                    el.clear()

    return pd.DataFrame(rows[1:], columns=rows[0])


def main() -> None:
    print(f"Loading raw Excel from {RAW_XLSX} ...")
    raw = load_raw_excel(RAW_XLSX)
    raw_row_count = len(raw)

    # 1. Data Quality Audit on Raw Data
    null_counts = {col: int(raw[col].isna().sum()) for col in raw.columns}
    empty_counts = {col: int((raw[col] == "").sum()) for col in raw.columns}
    dup_full_rows = int(raw.duplicated().sum())
    dup_tx_ids = int(raw["transaction_id"].duplicated().sum())

    text_cols = ["store_location", "product_category", "product_type", "product_detail"]
    whitespace_counts = {
        col: int((raw[col] != raw[col].astype(str).str.strip()).sum())
        for col in text_cols
    }

    # Trim whitespace
    df = raw.copy()
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # Cast numeric & date/time types
    df["TransactionID"] = df["transaction_id"].astype(int)
    df["TransactionQty"] = df["transaction_qty"].astype(int)
    df["StoreID"] = df["store_id"].astype(int)
    df["ProductID"] = df["product_id"].astype(int)
    df["UnitPrice"] = df["unit_price"].astype(float).round(2)

    origin = datetime(1899, 12, 30)
    date_dt = pd.to_timedelta(df["transaction_date"].astype(float), unit="D") + origin
    df["TransactionDate"] = date_dt.dt.strftime("%Y-%m-%d")

    time_sec = (df["transaction_time"].astype(float) * 86400).round().astype(int)
    # Clamp rare 86400 rollover if any
    time_sec = time_sec % 86400
    hours = time_sec // 3600
    minutes = (time_sec % 3600) // 60
    seconds = time_sec % 60
    df["TransactionTime"] = [f"{h:02d}:{m:02d}:{s:02d}" for h, m, s in zip(hours, minutes, seconds)]
    df["Hour"] = hours
    df["Minute"] = minutes
    df["TimeKey"] = hours * 100 + minutes
    df["Revenue"] = (df["TransactionQty"] * df["UnitPrice"]).round(2)

    df["StoreLocation"] = df["store_location"]
    df["ProductCategory"] = df["product_category"]
    df["ProductType"] = df["product_type"]
    df["ProductDetail"] = df["product_detail"]

    # Transaction ID sequence gap audit
    min_id, max_id = int(df["TransactionID"].min()), int(df["TransactionID"].max())
    missing_ids = sorted(set(range(min_id, max_id + 1)) - set(df["TransactionID"]))

    # Multi-price product audit
    price_groups = df.groupby("ProductID")["UnitPrice"].nunique()
    multi_price_pids = price_groups[price_groups > 1].index.tolist()
    multi_price_details = []
    for pid in sorted(multi_price_pids):
        sub = df[df["ProductID"] == pid]
        detail_name = sub["ProductDetail"].iloc[0]
        cat_name = sub["ProductCategory"].iloc[0]
        prices = (
            sub.groupby("UnitPrice")
            .agg(
                Transactions=("TransactionID", "count"),
                Stores=("StoreLocation", lambda x: sorted(x.unique().tolist())),
                MinDate=("TransactionDate", "min"),
                MaxDate=("TransactionDate", "max"),
            )
            .reset_index()
            .to_dict(orient="records")
        )
        multi_price_details.append(
            {
                "ProductID": int(pid),
                "ProductDetail": detail_name,
                "ProductCategory": cat_name,
                "PriceVariants": prices,
            }
        )

    # Outliers check (Revenue >= 50 or Qty >= 4)
    outliers_rev50 = (
        df[df["Revenue"] >= 50][
            [
                "TransactionID",
                "TransactionDate",
                "StoreLocation",
                "ProductCategory",
                "ProductDetail",
                "TransactionQty",
                "UnitPrice",
                "Revenue",
            ]
        ]
        .sort_values(["Revenue", "TransactionID"], ascending=[False, True])
        .to_dict(orient="records")
    )

    # Spelling variants check
    spelling_notes = []
    for variant in ["Jamacian", "Columbian"]:
        matches = sorted(df[df["ProductDetail"].str.contains(variant, case=False)]["ProductDetail"].unique().tolist())
        if matches:
            spelling_notes.append({"pattern": variant, "values": matches})

    # Verify totals
    total_rev = round(float(df["Revenue"].sum()), 2)
    total_tx = int(len(df))
    total_qty = int(df["TransactionQty"].sum())
    assert total_rev == 698812.33, f"Expected 698812.33, got {total_rev}"
    assert total_tx == 149116, f"Expected 149116, got {total_tx}"
    assert total_qty == 214470, f"Expected 214470, got {total_qty}"

    # 2. Build Star Schema Tables
    # FactSales
    fact_cols = [
        "TransactionID",
        "TransactionDate",
        "TransactionTime",
        "TimeKey",
        "StoreID",
        "ProductID",
        "TransactionQty",
        "UnitPrice",
        "Revenue",
    ]
    fact_sales = df[fact_cols].sort_values("TransactionID").reset_index(drop=True)

    # DimDate (continuous 2023-01-01 to 2023-06-30)
    dates = pd.date_range("2023-01-01", "2023-06-30", freq="D")
    dim_date = pd.DataFrame(
        {
            "Date": dates.strftime("%Y-%m-%d"),
            "Year": dates.year,
            "Quarter": ["Q" + str((m - 1) // 3 + 1) for m in dates.month],
            "QuarterNumber": (dates.month - 1) // 3 + 1,
            "MonthNumber": dates.month,
            "MonthName": dates.strftime("%B"),
            "MonthShort": dates.strftime("%b"),
            "YearMonth": dates.strftime("%Y-%m"),
            "YearMonthSort": dates.year * 100 + dates.month,
            "DayOfMonth": dates.day,
            "DayName": dates.strftime("%A"),
            "DayShort": dates.strftime("%a"),
            "DayNumber": dates.dayofweek + 1,  # 1=Mon .. 7=Sun
            "WeekdayWeekend": np.where(dates.dayofweek >= 5, "Weekend", "Weekday"),
            "IsWeekend": (dates.dayofweek >= 5).astype(int),
        }
    )

    # DimTime (1,440 minutes 00:00 to 23:59)
    time_rows = []
    for h in range(24):
        if h == 0:
            hr_label = "12:00 AM"
        elif h < 12:
            hr_label = f"{h:02d}:00 AM"
        elif h == 12:
            hr_label = "12:00 PM"
        else:
            hr_label = f"{h - 12:02d}:00 PM"

        if h < 6:
            tp, tp_sort = "Late Night", 1
        elif h < 12:
            tp, tp_sort = "Morning", 2
        elif h < 17:
            tp, tp_sort = "Afternoon", 3
        else:
            tp, tp_sort = "Evening", 4

        is_op = 1 if 6 <= h <= 20 else 0
        for m in range(60):
            time_rows.append(
                {
                    "TimeKey": h * 100 + m,
                    "TimeValue": f"{h:02d}:{m:02d}:00",
                    "Hour": h,
                    "Minute": m,
                    "HourLabel": hr_label,
                    "Hour24Label": f"{h:02d}:00",
                    "TimePeriod": tp,
                    "TimePeriodSort": tp_sort,
                    "IsOperatingHour": is_op,
                }
            )
    dim_time = pd.DataFrame(time_rows)

    # DimProduct (80 unique rows)
    dim_product = (
        df[["ProductID", "ProductCategory", "ProductType", "ProductDetail"]]
        .drop_duplicates()
        .sort_values("ProductID")
        .reset_index(drop=True)
    )
    assert len(dim_product) == 80, f"Expected 80 products, got {len(dim_product)}"

    # DimStore (3 unique rows with observed operating hours)
    store_hours_map = {}
    for sid, grp in df.groupby("StoreID"):
        min_h, max_h = int(grp["Hour"].min()), int(grp["Hour"].max())
        min_lbl = f"{min_h}:00 AM"
        max_lbl = f"{max_h - 12}:59 PM"
        store_hours_map[int(sid)] = f"{min_lbl} - {max_lbl}"

    dim_store = (
        df[["StoreID", "StoreLocation"]]
        .drop_duplicates()
        .sort_values("StoreID")
        .reset_index(drop=True)
    )
    dim_store["City"] = "New York"
    dim_store["State"] = "NY"
    dim_store["OperatingHours"] = dim_store["StoreID"].map(store_hours_map)
    assert len(dim_store) == 3

    # Export CSVs
    fact_sales.to_csv(CLEAN_DIR / "FactSales.csv", index=False)
    dim_date.to_csv(CLEAN_DIR / "DimDate.csv", index=False)
    dim_time.to_csv(CLEAN_DIR / "DimTime.csv", index=False)
    dim_product.to_csv(CLEAN_DIR / "DimProduct.csv", index=False)
    dim_store.to_csv(CLEAN_DIR / "DimStore.csv", index=False)
    print(f"Exported Star Schema CSVs to {CLEAN_DIR}")

    # Export Cleaned Multi-Sheet Excel Workbook via xlsxwriter
    xlsx_out = CLEAN_DIR / "Coffee_Shop_Sales_Cleaned.xlsx"
    wb = xlsxwriter.Workbook(str(xlsx_out), {"constant_memory": True})
    hdr_fmt = wb.add_format(
        {"bold": True, "bg_color": "#3B2F2F", "font_color": "#FFFFFF", "font_name": "Segoe UI", "font_size": 10}
    )
    cell_fmt = wb.add_format({"font_name": "Segoe UI", "font_size": 10})
    curr_fmt = wb.add_format({"font_name": "Segoe UI", "font_size": 10, "num_format": "$#,##0.00"})
    int_fmt = wb.add_format({"font_name": "Segoe UI", "font_size": 10, "num_format": "#,##0"})

    dict_rows = [
        ("FactSales", "TransactionID", "Integer", "Unique POS receipt line ID (1-149,456; 340 missing IDs)"),
        ("FactSales", "TransactionDate", "Date (YYYY-MM-DD)", "Foreign key to DimDate[Date] (2023-01-01 to 2023-06-30)"),
        ("FactSales", "TransactionTime", "Time (HH:MM:SS)", "Exact transaction timestamp"),
        ("FactSales", "TimeKey", "Integer (HHMM)", "Foreign key to DimTime[TimeKey]"),
        ("FactSales", "StoreID", "Integer", "Foreign key to DimStore[StoreID] (3, 5, 8)"),
        ("FactSales", "ProductID", "Integer", "Foreign key to DimProduct[ProductID] (80 SKUs)"),
        ("FactSales", "TransactionQty", "Integer", "Units sold in the line item"),
        ("FactSales", "UnitPrice", "Currency ($)", "Actual charged unit price (kept in Fact due to store/promo price variance)"),
        ("FactSales", "Revenue", "Currency ($)", "Calculated line revenue = TransactionQty * UnitPrice"),
        ("DimDate", "Date..IsWeekend", "Calendar Attributes", "181 continuous dates Jan-Jun 2023 marked as official Date Table"),
        ("DimTime", "TimeKey..IsOperatingHour", "Time Attributes", "1,440 minute-level keys with Hour, HourLabel, TimePeriod"),
        ("DimProduct", "ProductID..ProductDetail", "Product Hierarchy", "80 SKUs across 9 Categories and 29 Product Types (whitespace trimmed)"),
        ("DimStore", "StoreID..OperatingHours", "Store Attributes", "3 NYC Maven Roasters locations: Astoria, Lower Manhattan, Hell's Kitchen"),
    ]

    ws_dict = wb.add_worksheet("DataDictionary")
    for ci, col_name in enumerate(["Table", "Column", "DataType", "Description"]):
        ws_dict.write(0, ci, col_name, hdr_fmt)
    for ri, row_vals in enumerate(dict_rows, start=1):
        for ci, v in enumerate(row_vals):
            ws_dict.write(ri, ci, v, cell_fmt)

    def write_df_sheet(sheet_name: str, frame: pd.DataFrame, currency_cols=(), int_cols=()):
        ws = wb.add_worksheet(sheet_name)
        for ci, col_name in enumerate(frame.columns):
            ws.write(0, ci, col_name, hdr_fmt)
        cols = list(frame.columns)
        for ri, tup in enumerate(frame.itertuples(index=False, name=None), start=1):
            for ci, val in enumerate(tup):
                cname = cols[ci]
                if cname in currency_cols:
                    ws.write_number(ri, ci, float(val), curr_fmt)
                elif cname in int_cols:
                    ws.write_number(ri, ci, int(val), int_fmt)
                else:
                    ws.write(ri, ci, val, cell_fmt)

    write_df_sheet("DimStore", dim_store, int_cols=("StoreID",))
    write_df_sheet("DimProduct", dim_product, int_cols=("ProductID",))
    write_df_sheet("DimDate", dim_date, int_cols=("Year", "QuarterNumber", "MonthNumber", "YearMonthSort", "DayOfMonth", "DayNumber", "IsWeekend"))
    write_df_sheet("DimTime", dim_time, int_cols=("TimeKey", "Hour", "Minute", "TimePeriodSort", "IsOperatingHour"))
    write_df_sheet("FactSales", fact_sales, currency_cols=("UnitPrice", "Revenue"), int_cols=("TransactionID", "TimeKey", "StoreID", "ProductID", "TransactionQty"))
    wb.close()
    print(f"Exported cleaned Excel workbook to {xlsx_out}")

    # 3. Compute Comprehensive Analytical Ground Truth for Docs, Charts, PPTX, QA
    merged = fact_sales.merge(dim_date, left_on="TransactionDate", right_on="Date", how="left")
    merged = merged.merge(dim_time[["TimeKey", "Hour", "HourLabel", "Hour24Label", "TimePeriod", "TimePeriodSort"]], on="TimeKey", how="left")
    merged = merged.merge(dim_product, on="ProductID", how="left")
    merged = merged.merge(dim_store, on="StoreID", how="left")

    core_kpis = {
        "total_revenue": total_rev,
        "total_transactions": total_tx,
        "total_quantity_sold": total_qty,
        "average_transaction_value": round(total_rev / total_tx, 6),
        "average_items_per_transaction": round(total_qty / total_tx, 6),
        "average_selling_price": round(total_rev / total_qty, 6),
        "active_days": int(merged["Date"].nunique()),
        "average_daily_revenue": round(total_rev / merged["Date"].nunique(), 2),
        "average_daily_transactions": round(total_tx / merged["Date"].nunique(), 2),
    }

    # Monthly
    monthly = (
        merged.groupby(["MonthNumber", "MonthName", "MonthShort", "YearMonth"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
            Days=("Date", "nunique"),
        )
        .reset_index()
        .sort_values("MonthNumber")
    )
    monthly["Revenue"] = monthly["Revenue"].round(2)
    monthly["DailyAvgRevenue"] = (monthly["Revenue"] / monthly["Days"]).round(2)
    monthly["DailyAvgTransactions"] = (monthly["Transactions"] / monthly["Days"]).round(2)
    monthly["PrevMonthRevenue"] = monthly["Revenue"].shift(1)
    monthly["MoMRevenueChange"] = (monthly["Revenue"] - monthly["PrevMonthRevenue"]).round(2)
    monthly["MoMRevenueGrowthPct"] = ((monthly["Revenue"] / monthly["PrevMonthRevenue"] - 1) * 100).round(2)
    monthly["PrevMonthTransactions"] = monthly["Transactions"].shift(1)
    monthly["MoMTransactionsGrowthPct"] = ((monthly["Transactions"] / monthly["PrevMonthTransactions"] - 1) * 100).round(2)
    monthly["RunningTotalRevenue"] = monthly["Revenue"].cumsum().round(2)
    monthly["ATV"] = (monthly["Revenue"] / monthly["Transactions"]).round(2)
    jan_rev = float(monthly.iloc[0]["Revenue"])
    jun_rev = float(monthly.iloc[-1]["Revenue"])
    six_month_growth_pct = round((jun_rev / jan_rev - 1) * 100, 2)

    # Day of Week
    dow = (
        merged.groupby(["DayNumber", "DayName", "DayShort", "WeekdayWeekend"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
            Days=("Date", "nunique"),
        )
        .reset_index()
        .sort_values("DayNumber")
    )
    dow["Revenue"] = dow["Revenue"].round(2)
    dow["DailyAvgRevenue"] = (dow["Revenue"] / dow["Days"]).round(2)
    dow["DailyAvgTransactions"] = (dow["Transactions"] / dow["Days"]).round(2)
    dow["ATV"] = (dow["Revenue"] / dow["Transactions"]).round(2)

    # Weekday vs Weekend
    wd_we = (
        merged.groupby("WeekdayWeekend")
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
            Days=("Date", "nunique"),
        )
        .reset_index()
    )
    wd_we["Revenue"] = wd_we["Revenue"].round(2)
    wd_we["RevenueSharePct"] = (wd_we["Revenue"] / total_rev * 100).round(2)
    wd_we["DailyAvgRevenue"] = (wd_we["Revenue"] / wd_we["Days"]).round(2)
    wd_we["DailyAvgTransactions"] = (wd_we["Transactions"] / wd_we["Days"]).round(2)
    wd_we["ATV"] = (wd_we["Revenue"] / wd_we["Transactions"]).round(2)

    # Hourly
    hourly = (
        merged.groupby(["Hour", "HourLabel", "Hour24Label", "TimePeriod"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
        )
        .reset_index()
        .sort_values("Hour")
    )
    hourly["Revenue"] = hourly["Revenue"].round(2)
    hourly["RevenueSharePct"] = (hourly["Revenue"] / total_rev * 100).round(2)
    hourly["TransactionSharePct"] = (hourly["Transactions"] / total_tx * 100).round(2)
    hourly["ATV"] = (hourly["Revenue"] / hourly["Transactions"]).round(2)

    # Time Period
    time_period = (
        merged.groupby(["TimePeriodSort", "TimePeriod"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
        )
        .reset_index()
        .sort_values("TimePeriodSort")
    )
    time_period["Revenue"] = time_period["Revenue"].round(2)
    time_period["RevenueSharePct"] = (time_period["Revenue"] / total_rev * 100).round(2)
    time_period["TransactionSharePct"] = (time_period["Transactions"] / total_tx * 100).round(2)
    time_period["ATV"] = (time_period["Revenue"] / time_period["Transactions"]).round(2)

    # Day x Hour Matrix (Revenue & Transactions)
    day_hour_rev = (
        merged.pivot_table(index="DayNumber", columns="Hour", values="Revenue", aggfunc="sum", fill_value=0)
        .round(2)
    )
    day_hour_tx = (
        merged.pivot_table(index="DayNumber", columns="Hour", values="TransactionID", aggfunc="count", fill_value=0)
    )

    # Weekday vs Weekend Hourly Profile
    wd_we_hourly = (
        merged.pivot_table(index="Hour", columns="WeekdayWeekend", values="Revenue", aggfunc="sum", fill_value=0)
        .round(2)
    )
    # Normalize per day (130 weekdays, 51 weekend days)
    wd_we_hourly["WeekdayPerDay"] = (wd_we_hourly["Weekday"] / 130).round(2)
    wd_we_hourly["WeekendPerDay"] = (wd_we_hourly["Weekend"] / 51).round(2)

    # Product Categories
    categories = (
        merged.groupby("ProductCategory")
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
            SKUCount=("ProductID", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    categories["Revenue"] = categories["Revenue"].round(2)
    categories["RevenueSharePct"] = (categories["Revenue"] / total_rev * 100).round(2)
    categories["QuantitySharePct"] = (categories["Quantity"] / total_qty * 100).round(2)
    categories["ASP"] = (categories["Revenue"] / categories["Quantity"]).round(2)
    categories["ATV"] = (categories["Revenue"] / categories["Transactions"]).round(2)

    # Product Types
    product_types = (
        merged.groupby(["ProductCategory", "ProductType"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    product_types["Revenue"] = product_types["Revenue"].round(2)
    product_types["RevenueSharePct"] = (product_types["Revenue"] / total_rev * 100).round(2)
    product_types["QuantitySharePct"] = (product_types["Quantity"] / total_qty * 100).round(2)
    product_types["ASP"] = (product_types["Revenue"] / product_types["Quantity"]).round(2)

    # Products (by ProductDetail / ProductID)
    products = (
        merged.groupby(["ProductID", "ProductCategory", "ProductType", "ProductDetail"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
        )
        .reset_index()
    )
    products["Revenue"] = products["Revenue"].round(2)
    products["RevenueSharePct"] = (products["Revenue"] / total_rev * 100).round(2)
    products["QuantitySharePct"] = (products["Quantity"] / total_qty * 100).round(2)
    products["ASP"] = (products["Revenue"] / products["Quantity"]).round(2)

    top10_rev = products.sort_values("Revenue", ascending=False).head(10).to_dict(orient="records")
    top10_qty = products.sort_values("Quantity", ascending=False).head(10).to_dict(orient="records")
    bottom10_qty = products.sort_values("Quantity", ascending=True).head(10).to_dict(orient="records")
    bottom10_rev = products.sort_values("Revenue", ascending=True).head(10).to_dict(orient="records")

    # High volume / low revenue paradox (above median qty, below median ASP)
    med_qty = float(products["Quantity"].median())
    med_asp = float(products["ASP"].median())
    high_vol_low_rev = (
        products[(products["Quantity"] >= med_qty) & (products["ASP"] <= 2.50)]
        .sort_values("Quantity", ascending=False)
        .head(10)
        .to_dict(orient="records")
    )

    # Stores
    stores = (
        merged.groupby(["StoreID", "StoreLocation", "OperatingHours"])
        .agg(
            Revenue=("Revenue", "sum"),
            Transactions=("TransactionID", "count"),
            Quantity=("TransactionQty", "sum"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    stores["Revenue"] = stores["Revenue"].round(2)
    stores["RevenueSharePct"] = (stores["Revenue"] / total_rev * 100).round(2)
    stores["TransactionSharePct"] = (stores["Transactions"] / total_tx * 100).round(2)
    stores["ATV"] = (stores["Revenue"] / stores["Transactions"]).round(2)
    stores["ItemsPerTx"] = (stores["Quantity"] / stores["Transactions"]).round(2)
    stores["ASP"] = (stores["Revenue"] / stores["Quantity"]).round(2)
    stores["Rank"] = range(1, len(stores) + 1)

    store_month = (
        merged.pivot_table(index="MonthNumber", columns="StoreLocation", values="Revenue", aggfunc="sum")
        .round(2)
        .reset_index()
    )
    store_hour_rev = (
        merged.pivot_table(index="Hour", columns="StoreLocation", values="Revenue", aggfunc="sum", fill_value=0)
        .round(2)
        .reset_index()
    )
    store_hour_tx = (
        merged.pivot_table(index="Hour", columns="StoreLocation", values="TransactionID", aggfunc="count", fill_value=0)
        .reset_index()
    )
    store_cat_rev = (
        merged.pivot_table(index="ProductCategory", columns="StoreLocation", values="Revenue", aggfunc="sum", fill_value=0)
        .round(2)
        .reset_index()
    )

    report = {
        "generated_at": datetime.now().isoformat(),
        "data_quality_audit": {
            "raw_rows": raw_row_count,
            "cleaned_rows": total_tx,
            "rows_deleted": raw_row_count - total_tx,
            "null_counts": null_counts,
            "empty_string_counts": empty_counts,
            "duplicate_full_rows": dup_full_rows,
            "duplicate_transaction_ids": dup_tx_ids,
            "transaction_id_min": min_id,
            "transaction_id_max": max_id,
            "missing_transaction_id_count": len(missing_ids),
            "missing_transaction_id_sample": missing_ids[:20],
            "whitespace_trimmed_counts": whitespace_counts,
            "multi_price_product_count": len(multi_price_pids),
            "multi_price_products": multi_price_details,
            "outliers_revenue_gte_50_count": len(outliers_rev50),
            "outliers_revenue_gte_50": outliers_rev50,
            "spelling_variants": spelling_notes,
            "date_min": str(dim_date["Date"].min()),
            "date_max": str(dim_date["Date"].max()),
            "total_calendar_days": int(len(dim_date)),
            "unique_skus": int(len(dim_product)),
            "unique_stores": int(len(dim_store)),
        },
        "core_kpis": core_kpis,
        "six_month_revenue_growth_pct": six_month_growth_pct,
        "monthly": monthly.replace({np.nan: None}).to_dict(orient="records"),
        "day_of_week": dow.to_dict(orient="records"),
        "weekday_vs_weekend": wd_we.to_dict(orient="records"),
        "weekday_vs_weekend_hourly": wd_we_hourly.reset_index().to_dict(orient="records"),
        "hourly": hourly.to_dict(orient="records"),
        "time_period": time_period.to_dict(orient="records"),
        "day_hour_revenue_matrix": {str(idx): {str(col): float(val) for col, val in row.items()} for idx, row in day_hour_rev.iterrows()},
        "day_hour_tx_matrix": {str(idx): {str(col): int(val) for col, val in row.items()} for idx, row in day_hour_tx.iterrows()},
        "categories": categories.to_dict(orient="records"),
        "product_types": product_types.to_dict(orient="records"),
        "top10_products_revenue": top10_rev,
        "top10_products_quantity": top10_qty,
        "bottom10_products_quantity": bottom10_qty,
        "bottom10_products_revenue": bottom10_rev,
        "high_volume_low_price_products": high_vol_low_rev,
        "stores": stores.to_dict(orient="records"),
        "store_month_revenue": store_month.to_dict(orient="records"),
        "store_hour_revenue": store_hour_rev.to_dict(orient="records"),
        "store_hour_transactions": store_hour_tx.to_dict(orient="records"),
        "store_category_revenue": store_cat_rev.to_dict(orient="records"),
    }

    report_path = DATA_DIR / "validation_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Saved validation report to {report_path}")
    print(f"Verified Totals -> Revenue: ${total_rev:,.2f} | Transactions: {total_tx:,} | Qty: {total_qty:,}")


if __name__ == "__main__":
    main()
