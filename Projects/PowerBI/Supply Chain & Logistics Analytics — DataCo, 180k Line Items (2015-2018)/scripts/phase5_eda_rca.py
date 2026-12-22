"""
Phase 4 & Phase 5/7: DAX Validation + Deep EDA & Root Cause Analysis
====================================================================
Reads the validated Star Schema CSVs from data/StarSchema/ and computes:
  1. Exact Python-verified reference values for every DAX measure
     -> docs/dax_validation_results.json
  2. Comprehensive EDA & Root Cause Analysis datasets
     -> docs/eda_rca_summary.json
     -> data/EDA/*.csv (summary tables for dashboards, charts & PPTX)

Also trains an interpretable Logistic Regression + Random Forest diagnostic
on valid order-level records to quantify factors associated with late delivery.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from scipy import stats

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
STAR_DIR = PROJECT_ROOT / "data" / "StarSchema"
EDA_DIR = PROJECT_ROOT / "data" / "EDA"
DOCS_DIR = PROJECT_ROOT / "docs"
EDA_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def load_star():
    fact = pd.read_csv(STAR_DIR / "FactOrders.csv", encoding="utf-8-sig")
    dim_date = pd.read_csv(STAR_DIR / "DimDate.csv", encoding="utf-8-sig")
    dim_cust = pd.read_csv(STAR_DIR / "DimCustomer.csv", encoding="utf-8-sig", keep_default_na=False, dtype={"Customer Zipcode": str})
    dim_prod = pd.read_csv(STAR_DIR / "DimProduct.csv", encoding="utf-8-sig")
    dim_geo = pd.read_csv(STAR_DIR / "DimGeography.csv", encoding="utf-8-sig")
    dim_ship = pd.read_csv(STAR_DIR / "DimShipping.csv", encoding="utf-8-sig")

    # Join full denormalized analytical view (simulates Star Schema filter context)
    df = (
        fact.merge(dim_date[["Date", "Year", "Quarter", "Year Quarter", "Month Number", "Month Short", "Year Month", "Year Month Sort", "Day of Week Name", "Day of Week Number", "Is Weekend", "Is Full Basket Regime"]], left_on="Order Date", right_on="Date", how="left")
        .merge(dim_cust[["Customer Id", "Customer Full Name", "Customer Segment", "Customer City", "Customer State", "Customer Country"]], on="Customer Id", how="left")
        .merge(dim_prod[["Product Id", "Product Name", "Category Id", "Category Name", "Category Display Name", "Department Name"]], on="Product Id", how="left")
        .merge(dim_geo[["Geography Key", "Market", "Order Region", "Order Country", "Order State", "Order City"]], on="Geography Key", how="left")
        .merge(dim_ship[["Shipping Key", "Shipping Mode", "Delivery Status", "Shipping SLA Tier", "Is Canceled Delivery", "Shipping Mode Sort"]], on="Shipping Key", how="left")
    )
    df["Order DateTime_dt"] = pd.to_datetime(df["Order DateTime"])
    df["Order Hour"] = df["Order DateTime_dt"].dt.hour
    return df, fact, dim_date, dim_cust, dim_prod, dim_geo, dim_ship


def build_order_grain(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse FactOrders to exact 1-row-per-Order Id grain for operational KPIs."""
    orders = (
        df.groupby("Order Id", as_index=False)
        .agg(
            Order_Date=("Order Date", "first"),
            Year=("Year", "first"),
            Year_Month=("Year Month", "first"),
            Year_Month_Sort=("Year Month Sort", "first"),
            Month_Number=("Month Number", "first"),
            Month_Short=("Month Short", "first"),
            Quarter=("Quarter", "first"),
            Day_of_Week=("Day of Week Name", "first"),
            Day_of_Week_Num=("Day of Week Number", "first"),
            Is_Weekend=("Is Weekend", "first"),
            Order_Hour=("Order Hour", "first"),
            Is_Full_Basket=("Is Full Basket Regime", "first"),
            Order_Status=("Order Status", "first"),
            Payment_Type=("Payment Type", "first"),
            Is_Valid_Order=("Is Valid Order", "first"),
            Is_Shipped_Order=("Is Shipped Order", "first"),
            Is_Late_Delivery=("Is Late Delivery", "first"),
            Actual_Shipping_Days=("Actual Shipping Days", "first"),
            Scheduled_Shipping_Days=("Scheduled Shipping Days", "first"),
            Shipping_Delay_Days=("Shipping Delay Days", "first"),
            Shipping_Mode=("Shipping Mode", "first"),
            Shipping_Mode_Sort=("Shipping Mode Sort", "first"),
            Delivery_Status=("Delivery Status", "first"),
            Customer_Id=("Customer Id", "first"),
            Customer_Segment=("Customer Segment", "first"),
            Market=("Market", "first"),
            Order_Region=("Order Region", "first"),
            Order_Country=("Order Country", "first"),
            Items_In_Order=("Order Item Id", "count"),
            Total_Qty=("Quantity", "sum"),
            Gross_Sales=("Gross Sales", "sum"),
            Discount_Amount=("Discount Amount", "sum"),
            Net_Sales=("Net Sales", "sum"),
            Profit=("Profit", "sum"),
        )
    )
    orders["Is_On_Time_Or_Early"] = np.where(
        (orders["Is_Valid_Order"] == 1) & (orders["Is_Late_Delivery"] == 0), 1, 0
    )
    orders["Is_Advance"] = (orders["Delivery_Status"] == "Advance shipping").astype(int)
    orders["Is_On_Time_Exact"] = (orders["Delivery_Status"] == "Shipping on time").astype(int)
    orders["Profit_Margin"] = orders["Profit"] / orders["Net_Sales"]
    return orders


def main():
    print("Loading Star Schema tables...")
    df, fact, dim_date, dim_cust, dim_prod, dim_geo, dim_ship = load_star()
    orders = build_order_grain(df)
    valid_df = df[df["Is Valid Order"] == 1]
    valid_orders = orders[orders["Is_Valid_Order"] == 1]

    # =======================================================================
    # 1. DAX MEASURE VALIDATION BASELINES
    # =======================================================================
    gross_sales = float(df["Gross Sales"].sum())
    discount_amt = float(df["Discount Amount"].sum())
    net_sales = float(df["Net Sales"].sum())
    total_profit = float(df["Profit"].sum())
    total_qty = int(df["Quantity"].sum())
    total_items = int(len(df))
    total_orders = int(len(orders))
    valid_orders_cnt = int(len(valid_orders))
    canceled_orders_cnt = int((orders["Is_Valid_Order"] == 0).sum())
    canceled_fraud_sales = float(df.loc[df["Is Valid Order"] == 0, "Net Sales"].sum())
    canceled_fraud_profit = float(df.loc[df["Is Valid Order"] == 0, "Profit"].sum())

    valid_net_sales = float(valid_df["Net Sales"].sum())
    valid_profit = float(valid_df["Profit"].sum())
    valid_gross_sales = float(valid_df["Gross Sales"].sum())

    late_orders_valid = int(valid_orders["Is_Late_Delivery"].sum())
    ontime_early_valid = int(valid_orders["Is_On_Time_Or_Early"].sum())
    advance_valid = int(valid_orders["Is_Advance"].sum())
    ontime_exact_valid = int(valid_orders["Is_On_Time_Exact"].sum())
    late_orders_all = int(orders["Is_Late_Delivery"].sum())

    total_customers = int(df["Customer Id"].nunique())
    valid_customers = int(valid_df["Customer Id"].nunique())

    # Product profitability summary
    prod_summary = (
        df.groupby(["Product Id", "Product Name", "Category Display Name", "Category Name", "Department Name"], as_index=False)
        .agg(
            Items=("Order Item Id", "count"),
            Orders=("Order Id", "nunique"),
            Quantity=("Quantity", "sum"),
            Gross_Sales=("Gross Sales", "sum"),
            Discount_Amount=("Discount Amount", "sum"),
            Net_Sales=("Net Sales", "sum"),
            Profit=("Profit", "sum"),
            Loss_Items=("Is Profitable Item", lambda s: int((s == 0).sum())),
            Late_Orders_Share=("Is Late Delivery", "mean"),
        )
    )
    prod_summary["Profit_Margin_Pct"] = prod_summary["Profit"] / prod_summary["Net_Sales"] * 100
    prod_summary["Discount_Rate_Pct"] = prod_summary["Discount_Amount"] / prod_summary["Gross_Sales"] * 100
    prod_summary["Loss_Items_Strict"] = (
        df[df["Profit"] < 0].groupby("Product Id")["Order Item Id"].count().reindex(prod_summary["Product Id"], fill_value=0).values
    )
    loss_making_products = int((prod_summary["Profit"] < 0).sum())

    # YoY Metrics (2015, 2016, 2017 full years; 2018 = Jan only)
    yearly_fin = (
        df.groupby("Year", as_index=False)
        .agg(
            Items=("Order Item Id", "count"),
            Orders=("Order Id", "nunique"),
            Gross_Sales=("Gross Sales", "sum"),
            Discount_Amount=("Discount Amount", "sum"),
            Net_Sales=("Net Sales", "sum"),
            Profit=("Profit", "sum"),
        )
    )
    yearly_fin["Profit_Margin_Pct"] = yearly_fin["Profit"] / yearly_fin["Net_Sales"] * 100
    yearly_fin["Discount_Rate_Pct"] = yearly_fin["Discount_Amount"] / yearly_fin["Gross_Sales"] * 100
    yearly_fin["Items_Per_Order"] = yearly_fin["Items"] / yearly_fin["Orders"]

    # Order-level late rate by year (valid orders)
    yr_late = valid_orders.groupby("Year", as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Actual_Days=("Actual_Shipping_Days", "mean"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    )
    yr_late["Late_Rate_Pct"] = yr_late["Late_Orders"] / yr_late["Valid_Orders"] * 100
    yearly_fin = yearly_fin.merge(yr_late, on="Year", how="left")

    y2015_ns = float(yearly_fin.loc[yearly_fin["Year"] == 2015, "Net_Sales"].iloc[0])
    y2016_ns = float(yearly_fin.loc[yearly_fin["Year"] == 2016, "Net_Sales"].iloc[0])
    y2017_ns = float(yearly_fin.loc[yearly_fin["Year"] == 2017, "Net_Sales"].iloc[0])
    y2015_pf = float(yearly_fin.loc[yearly_fin["Year"] == 2015, "Profit"].iloc[0])
    y2016_pf = float(yearly_fin.loc[yearly_fin["Year"] == 2016, "Profit"].iloc[0])
    y2017_pf = float(yearly_fin.loc[yearly_fin["Year"] == 2017, "Profit"].iloc[0])

    # Customer metrics
    cust_agg = (
        df.groupby(["Customer Id", "Customer Full Name", "Customer Segment", "Customer Country", "Customer State", "Customer City"], as_index=False)
        .agg(
            Orders=("Order Id", "nunique"),
            Items=("Order Item Id", "count"),
            Net_Sales=("Net Sales", "sum"),
            Profit=("Profit", "sum"),
            First_Order=("Order Date", "min"),
            Last_Order=("Order Date", "max"),
        )
    )
    cust_agg["AOV"] = cust_agg["Net_Sales"] / cust_agg["Orders"]
    cust_agg["Profit_Margin_Pct"] = cust_agg["Profit"] / cust_agg["Net_Sales"] * 100
    cust_agg["Is_Repeat"] = (cust_agg["Orders"] >= 2).astype(int)
    repeat_customers = int(cust_agg["Is_Repeat"].sum())

    # Pareto concentration
    cust_sorted = cust_agg.sort_values("Net_Sales", ascending=False).reset_index(drop=True)
    cust_sorted["Cum_Share"] = cust_sorted["Net_Sales"].cumsum() / cust_sorted["Net_Sales"].sum()
    top10_cust_rev = float(cust_sorted.head(10)["Net_Sales"].sum())
    top20pct_n = int(np.ceil(len(cust_sorted) * 0.20))
    top20pct_share = float(cust_sorted.head(top20pct_n)["Net_Sales"].sum() / net_sales * 100)

    # Late vs On-Time Profit & Order Value Impact (Valid Orders)
    late_vs_ontime = (
        valid_orders.groupby("Is_Late_Delivery", as_index=False)
        .agg(
            Orders=("Order Id", "count"),
            Net_Sales=("Net_Sales", "sum"),
            Profit=("Profit", "sum"),
            AOV=("Net_Sales", "mean"),
            Avg_Profit=("Profit", "mean"),
            Avg_Actual_Days=("Actual_Shipping_Days", "mean"),
            Avg_Sched_Days=("Scheduled_Shipping_Days", "mean"),
            Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
            Discount_Sum=("Discount_Amount", "sum"),
            Gross_Sum=("Gross_Sales", "sum"),
        )
    )
    late_vs_ontime["Margin_Pct"] = late_vs_ontime["Profit"] / late_vs_ontime["Net_Sales"] * 100
    late_vs_ontime["Discount_Rate_Pct"] = late_vs_ontime["Discount_Sum"] / late_vs_ontime["Gross_Sum"] * 100

    # Statistical t-test on Profit Margin between Late and On-Time valid orders
    m_late = valid_orders.loc[valid_orders["Is_Late_Delivery"] == 1, "Profit_Margin"].dropna()
    m_ok = valid_orders.loc[valid_orders["Is_Late_Delivery"] == 0, "Profit_Margin"].dropna()
    t_stat, p_val = stats.ttest_ind(m_late, m_ok, equal_var=False)

    dax_validation = {
        "Financial_All_Orders": {
            "Gross Sales": round(gross_sales, 2),
            "Discount Amount": round(discount_amt, 2),
            "Discount Rate %": round(discount_amt / gross_sales * 100, 2),
            "Net Sales": round(net_sales, 2),
            "Total Profit": round(total_profit, 2),
            "Profit Margin %": round(total_profit / net_sales * 100, 2),
            "Profit Margin on Gross %": round(total_profit / gross_sales * 100, 2),
            "Total Quantity": total_qty,
            "Total Order Items": total_items,
            "Total Orders": total_orders,
            "Average Order Value": round(net_sales / total_orders, 2),
            "Average Profit per Order": round(total_profit / total_orders, 2),
            "Avg Items per Order": round(total_items / total_orders, 2),
            "Loss-Making Items Count": int((df["Profit"] < 0).sum()),
            "Loss-Making Items %": round((df["Profit"] < 0).mean() * 100, 2),
            "Loss-Making Items Dollar Loss": round(float(df.loc[df["Profit"] < 0, "Profit"].sum()), 2),
        },
        "Financial_Valid_vs_Canceled": {
            "Valid Orders": valid_orders_cnt,
            "Valid Orders %": round(valid_orders_cnt / total_orders * 100, 2),
            "Valid Net Sales": round(valid_net_sales, 2),
            "Valid Profit": round(valid_profit, 2),
            "Valid Profit Margin %": round(valid_profit / valid_net_sales * 100, 2),
            "Canceled & Fraud Orders": canceled_orders_cnt,
            "Canceled & Fraud Orders %": round(canceled_orders_cnt / total_orders * 100, 2),
            "Canceled Orders Only": int((orders["Order_Status"] == "CANCELED").sum()),
            "Suspected Fraud Orders Only": int((orders["Order_Status"] == "SUSPECTED_FRAUD").sum()),
            "Canceled & Fraud Items": int((df["Is Valid Order"] == 0).sum()),
            "Canceled & Fraud Net Sales": round(canceled_fraud_sales, 2),
            "Canceled & Fraud Profit": round(canceled_fraud_profit, 2),
        },
        "Time_Intelligence_Annual": {
            "2015 Net Sales": round(y2015_ns, 2),
            "2016 Net Sales": round(y2016_ns, 2),
            "2017 Net Sales": round(y2017_ns, 2),
            "Sales Growth 2016 vs 2015 %": round((y2016_ns - y2015_ns) / y2015_ns * 100, 2),
            "Sales Growth 2017 vs 2016 %": round((y2017_ns - y2016_ns) / y2016_ns * 100, 2),
            "2015 Profit": round(y2015_pf, 2),
            "2016 Profit": round(y2016_pf, 2),
            "2017 Profit": round(y2017_pf, 2),
            "Profit Growth 2016 vs 2015 %": round((y2016_pf - y2015_pf) / y2015_pf * 100, 2),
            "Profit Growth 2017 vs 2016 %": round((y2017_pf - y2016_pf) / y2016_pf * 100, 2),
            "2018 YTD (Jan Only) Net Sales": round(float(yearly_fin.loc[yearly_fin["Year"] == 2018, "Net_Sales"].iloc[0]), 2),
        },
        "Operational_Order_Grain": {
            "Late Delivery Orders (Valid)": late_orders_valid,
            "Late Delivery Rate % (Valid)": round(late_orders_valid / valid_orders_cnt * 100, 2),
            "On-Time & Early Orders (Valid)": ontime_early_valid,
            "On-Time Delivery Rate % (Valid)": round(ontime_early_valid / valid_orders_cnt * 100, 2),
            "Advance Shipping Orders (Valid)": advance_valid,
            "Exact On-Time Orders (Valid)": ontime_exact_valid,
            "Late Delivery Orders (All)": late_orders_all,
            "Late Delivery Rate % (All)": round(late_orders_all / total_orders * 100, 2),
            "Avg Actual Shipping Days (Valid)": round(float(valid_orders["Actual_Shipping_Days"].mean()), 2),
            "Avg Scheduled Shipping Days (Valid)": round(float(valid_orders["Scheduled_Shipping_Days"].mean()), 2),
            "Avg Shipping Delay Days (Valid)": round(float(valid_orders["Shipping_Delay_Days"].mean()), 2),
            "Net Sales at Risk (Late Valid Orders)": round(float(valid_orders.loc[valid_orders["Is_Late_Delivery"] == 1, "Net_Sales"].sum()), 2),
            "Profit on Late Valid Orders": round(float(valid_orders.loc[valid_orders["Is_Late_Delivery"] == 1, "Profit"].sum()), 2),
        },
        "Customer_KPIs": {
            "Total Customers": total_customers,
            "Valid Order Customers": valid_customers,
            "Revenue per Customer": round(net_sales / total_customers, 2),
            "Profit per Customer": round(total_profit / total_customers, 2),
            "Avg Orders per Customer": round(total_orders / total_customers, 2),
            "Repeat Customers (2+ Orders)": repeat_customers,
            "Repeat Customer Rate %": round(repeat_customers / total_customers * 100, 2),
            "Top 10 Customers Net Sales": round(top10_cust_rev, 2),
            "Top 10 Customers Revenue Share %": round(top10_cust_rev / net_sales * 100, 2),
            "Top 20% Customers Revenue Share %": round(top20pct_share, 2),
        },
        "Product_KPIs": {
            "Total Products": int(len(prod_summary)),
            "Total Categories (Display)": int(df["Category Display Name"].nunique()),
            "Total Departments": int(df["Department Name"].nunique()),
            "Loss-Making Products (Net Profit < 0)": loss_making_products,
            "Profitable Products (Net Profit > 0)": int((prod_summary["Profit"] > 0).sum()),
            "Top Category by Profit": str(df.groupby("Category Display Name")["Profit"].sum().idxmax()),
            "Top Category Profit": round(float(df.groupby("Category Display Name")["Profit"].sum().max()), 2),
            "Top Category Profit Share %": round(float(df.groupby("Category Display Name")["Profit"].sum().max() / total_profit * 100), 2),
            "Top Product by Revenue": str(prod_summary.sort_values("Net_Sales", ascending=False).iloc[0]["Product Name"]),
            "Top Product Revenue": round(float(prod_summary["Net_Sales"].max()), 2),
            "Top Product by Profit": str(prod_summary.sort_values("Profit", ascending=False).iloc[0]["Product Name"]),
            "Top Product Profit": round(float(prod_summary["Profit"].max()), 2),
        },
    }

    with open(DOCS_DIR / "dax_validation_results.json", "w", encoding="utf-8") as f:
        json.dump(dax_validation, f, indent=2)
    print("Saved docs/dax_validation_results.json")

    # =======================================================================
    # 2. SAVE EDA SUMMARY CSVs
    # =======================================================================
    # 2a. Monthly Trend
    monthly = (
        df.groupby(["Year Month", "Year Month Sort", "Year", "Month Number", "Is Full Basket Regime"], as_index=False)
        .agg(
            Items=("Order Item Id", "count"),
            Orders=("Order Id", "nunique"),
            Gross_Sales=("Gross Sales", "sum"),
            Discount_Amount=("Discount Amount", "sum"),
            Net_Sales=("Net Sales", "sum"),
            Profit=("Profit", "sum"),
        )
        .sort_values("Year Month Sort")
    )
    m_ops = valid_orders.groupby("Year_Month", as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Actual_Days=("Actual_Shipping_Days", "mean"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    )
    monthly = monthly.merge(m_ops, left_on="Year Month", right_on="Year_Month", how="left").drop(columns=["Year_Month"])
    monthly["Profit_Margin_Pct"] = monthly["Profit"] / monthly["Net_Sales"] * 100
    monthly["Late_Rate_Pct"] = monthly["Late_Orders"] / monthly["Valid_Orders"] * 100
    monthly["Items_Per_Order"] = monthly["Items"] / monthly["Orders"]
    monthly.to_csv(EDA_DIR / "monthly_trend.csv", index=False)

    # 2b. Yearly Trend
    yearly_fin.to_csv(EDA_DIR / "yearly_summary.csv", index=False)

    # 2c. Shipping Mode (Order Grain, Valid & All)
    ship_all = orders.groupby(["Shipping_Mode", "Shipping_Mode_Sort"], as_index=False).agg(
        All_Orders=("Order Id", "count"),
        Canceled_Orders=("Is_Valid_Order", lambda s: int((s == 0).sum())),
        All_Late_Orders=("Is_Late_Delivery", "sum"),
    )
    ship_valid = valid_orders.groupby(["Shipping_Mode", "Shipping_Mode_Sort"], as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Advance_Orders=("Is_Advance", "sum"),
        Exact_OnTime_Orders=("Is_On_Time_Exact", "sum"),
        OnTime_Or_Early_Orders=("Is_On_Time_Or_Early", "sum"),
        Avg_Actual_Days=("Actual_Shipping_Days", "mean"),
        Avg_Sched_Days=("Scheduled_Shipping_Days", "mean"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
        Net_Sales=("Net_Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    ship_summary = ship_all.merge(ship_valid, on=["Shipping_Mode", "Shipping_Mode_Sort"]).sort_values("Shipping_Mode_Sort")
    ship_summary["Late_Rate_Valid_Pct"] = ship_summary["Late_Orders"] / ship_summary["Valid_Orders"] * 100
    ship_summary["OnTime_Rate_Valid_Pct"] = ship_summary["OnTime_Or_Early_Orders"] / ship_summary["Valid_Orders"] * 100
    ship_summary["Late_Rate_All_Pct"] = ship_summary["All_Late_Orders"] / ship_summary["All_Orders"] * 100
    ship_summary["Share_of_Orders_Pct"] = ship_summary["Valid_Orders"] / valid_orders_cnt * 100
    ship_summary["Share_of_Late_Orders_Pct"] = ship_summary["Late_Orders"] / late_orders_valid * 100
    ship_summary["Profit_Margin_Pct"] = ship_summary["Profit"] / ship_summary["Net_Sales"] * 100
    ship_summary.to_csv(EDA_DIR / "shipping_mode_summary.csv", index=False)

    # 2d. Regional Summary (Order Grain for Ops + Item Grain for Financials)
    reg_fin = df.groupby(["Market", "Order Region"], as_index=False).agg(
        Items=("Order Item Id", "count"),
        All_Orders=("Order Id", "nunique"),
        Customers=("Customer Id", "nunique"),
        Gross_Sales=("Gross Sales", "sum"),
        Discount_Amount=("Discount Amount", "sum"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    reg_ops = valid_orders.groupby(["Market", "Order_Region"], as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Actual_Days=("Actual_Shipping_Days", "mean"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    )
    reg_summary = reg_fin.merge(reg_ops, left_on=["Market", "Order Region"], right_on=["Market", "Order_Region"]).drop(columns=["Order_Region"])
    reg_summary["Profit_Margin_Pct"] = reg_summary["Profit"] / reg_summary["Net_Sales"] * 100
    reg_summary["Discount_Rate_Pct"] = reg_summary["Discount_Amount"] / reg_summary["Gross_Sales"] * 100
    reg_summary["Late_Rate_Valid_Pct"] = reg_summary["Late_Orders"] / reg_summary["Valid_Orders"] * 100
    reg_summary["Revenue_Share_Pct"] = reg_summary["Net_Sales"] / net_sales * 100
    reg_summary["AOV"] = reg_summary["Net_Sales"] / reg_summary["All_Orders"]
    reg_summary = reg_summary.sort_values("Net_Sales", ascending=False)
    reg_summary.to_csv(EDA_DIR / "region_summary.csv", index=False)

    # 2e. Market Summary
    mkt_fin = df.groupby("Market", as_index=False).agg(
        Items=("Order Item Id", "count"),
        All_Orders=("Order Id", "nunique"),
        Customers=("Customer Id", "nunique"),
        Gross_Sales=("Gross Sales", "sum"),
        Discount_Amount=("Discount Amount", "sum"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    mkt_ops = valid_orders.groupby("Market", as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Actual_Days=("Actual_Shipping_Days", "mean"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    )
    mkt_summary = mkt_fin.merge(mkt_ops, on="Market")
    mkt_summary["Profit_Margin_Pct"] = mkt_summary["Profit"] / mkt_summary["Net_Sales"] * 100
    mkt_summary["Late_Rate_Valid_Pct"] = mkt_summary["Late_Orders"] / mkt_summary["Valid_Orders"] * 100
    mkt_summary["Revenue_Share_Pct"] = mkt_summary["Net_Sales"] / net_sales * 100
    mkt_summary = mkt_summary.sort_values("Net_Sales", ascending=False)
    mkt_summary.to_csv(EDA_DIR / "market_summary.csv", index=False)

    # 2f. Country Summary
    cty_fin = df.groupby(["Market", "Order Region", "Order Country"], as_index=False).agg(
        All_Orders=("Order Id", "nunique"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    cty_ops = valid_orders.groupby("Order_Country", as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    )
    cty_summary = cty_fin.merge(cty_ops, left_on="Order Country", right_on="Order_Country", how="left").drop(columns=["Order_Country"])
    cty_summary["Profit_Margin_Pct"] = cty_summary["Profit"] / cty_summary["Net_Sales"] * 100
    cty_summary["Late_Rate_Valid_Pct"] = cty_summary["Late_Orders"] / cty_summary["Valid_Orders"] * 100
    cty_summary = cty_summary.sort_values("Net_Sales", ascending=False)
    cty_summary.to_csv(EDA_DIR / "country_summary.csv", index=False)

    # 2g. Category & Department Summary
    cat_summary = df.groupby(["Category Id", "Category Display Name", "Department Name"], as_index=False).agg(
        Items=("Order Item Id", "count"),
        Orders=("Order Id", "nunique"),
        Quantity=("Quantity", "sum"),
        Gross_Sales=("Gross Sales", "sum"),
        Discount_Amount=("Discount Amount", "sum"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    cat_summary["Profit_Margin_Pct"] = cat_summary["Profit"] / cat_summary["Net_Sales"] * 100
    cat_summary["Discount_Rate_Pct"] = cat_summary["Discount_Amount"] / cat_summary["Gross_Sales"] * 100
    cat_summary["Revenue_Share_Pct"] = cat_summary["Net_Sales"] / net_sales * 100
    cat_summary["Profit_Share_Pct"] = cat_summary["Profit"] / total_profit * 100
    cat_summary = cat_summary.sort_values("Net_Sales", ascending=False)
    cat_summary.to_csv(EDA_DIR / "category_summary.csv", index=False)

    dept_summary = df.groupby("Department Name", as_index=False).agg(
        Items=("Order Item Id", "count"),
        Orders=("Order Id", "nunique"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    dept_summary["Profit_Margin_Pct"] = dept_summary["Profit"] / dept_summary["Net_Sales"] * 100
    dept_summary["Revenue_Share_Pct"] = dept_summary["Net_Sales"] / net_sales * 100
    dept_summary["Profit_Share_Pct"] = dept_summary["Profit"] / total_profit * 100
    dept_summary.sort_values("Net_Sales", ascending=False).to_csv(EDA_DIR / "department_summary.csv", index=False)

    # 2h. Product Summary
    prod_summary = prod_summary.sort_values("Net_Sales", ascending=False)
    prod_summary.to_csv(EDA_DIR / "product_summary.csv", index=False)

    # 2i. Customer Segment & Top Customers & State Concentration
    seg_fin = df.groupby("Customer Segment", as_index=False).agg(
        Customers=("Customer Id", "nunique"),
        Orders=("Order Id", "nunique"),
        Items=("Order Item Id", "count"),
        Gross_Sales=("Gross Sales", "sum"),
        Discount_Amount=("Discount Amount", "sum"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    seg_ops = valid_orders.groupby("Customer_Segment", as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
    )
    seg_summary = seg_fin.merge(seg_ops, left_on="Customer Segment", right_on="Customer_Segment").drop(columns=["Customer_Segment"])
    seg_summary["Revenue_Share_Pct"] = seg_summary["Net_Sales"] / net_sales * 100
    seg_summary["Profit_Margin_Pct"] = seg_summary["Profit"] / seg_summary["Net_Sales"] * 100
    seg_summary["AOV"] = seg_summary["Net_Sales"] / seg_summary["Orders"]
    seg_summary["Orders_Per_Customer"] = seg_summary["Orders"] / seg_summary["Customers"]
    seg_summary["Revenue_Per_Customer"] = seg_summary["Net_Sales"] / seg_summary["Customers"]
    seg_summary["Late_Rate_Valid_Pct"] = seg_summary["Late_Orders"] / seg_summary["Valid_Orders"] * 100
    seg_summary.to_csv(EDA_DIR / "customer_segment_summary.csv", index=False)

    cust_sorted.head(50).to_csv(EDA_DIR / "top_50_customers.csv", index=False)
    cust_freq = cust_agg["Orders"].value_counts().sort_index().reset_index()
    cust_freq.columns = ["Order_Count_Bucket", "Customer_Count"]
    cust_freq.to_csv(EDA_DIR / "customer_frequency_dist.csv", index=False)

    cust_geo = cust_agg.groupby(["Customer Country", "Customer State"], as_index=False).agg(
        Customers=("Customer Id", "count"),
        Orders=("Orders", "sum"),
        Net_Sales=("Net_Sales", "sum"),
        Profit=("Profit", "sum"),
    ).sort_values("Customers", ascending=False)
    cust_geo.to_csv(EDA_DIR / "customer_geo_distribution.csv", index=False)

    # 2j. Discount Rate Bucket vs Profit Margin
    df["Discount_Bucket"] = pd.cut(
        df["Discount Rate Source"] * 100,
        bins=[-0.01, 0, 5, 10, 15, 20, 25.01],
        labels=["0%", "1-5%", "6-10%", "11-15%", "16-20%", "21-25%"],
    )
    disc_bucket = df.groupby("Discount_Bucket", observed=False, as_index=False).agg(
        Items=("Order Item Id", "count"),
        Gross_Sales=("Gross Sales", "sum"),
        Discount_Amount=("Discount Amount", "sum"),
        Net_Sales=("Net Sales", "sum"),
        Profit=("Profit", "sum"),
        Loss_Items=("Profit", lambda s: int((s < 0).sum())),
    )
    disc_bucket["Profit_Margin_Pct"] = disc_bucket["Profit"] / disc_bucket["Net_Sales"] * 100
    disc_bucket["Loss_Rate_Pct"] = disc_bucket["Loss_Items"] / disc_bucket["Items"] * 100
    disc_bucket.to_csv(EDA_DIR / "discount_profitability.csv", index=False)

    # 2k. Payment Type / Order Status / Fraud & Cancellation
    pay_summary = orders.groupby("Payment_Type", as_index=False).agg(
        Orders=("Order Id", "count"),
        Valid_Orders=("Is_Valid_Order", "sum"),
        Canceled_Orders=("Order_Status", lambda s: int((s == "CANCELED").sum())),
        Fraud_Orders=("Order_Status", lambda s: int((s == "SUSPECTED_FRAUD").sum())),
        Net_Sales=("Net_Sales", "sum"),
        Profit=("Profit", "sum"),
    )
    pay_summary["Fraud_Rate_Pct"] = pay_summary["Fraud_Orders"] / pay_summary["Orders"] * 100
    pay_summary["Cancel_Rate_Pct"] = pay_summary["Canceled_Orders"] / pay_summary["Orders"] * 100
    pay_valid_late = valid_orders.groupby("Payment_Type", as_index=False)["Is_Late_Delivery"].mean()
    pay_valid_late["Late_Rate_Valid_Pct"] = pay_valid_late["Is_Late_Delivery"] * 100
    pay_summary = pay_summary.merge(pay_valid_late[["Payment_Type", "Late_Rate_Valid_Pct"]], on="Payment_Type", how="left")
    pay_summary.to_csv(EDA_DIR / "payment_fraud_summary.csv", index=False)

    status_summary = orders.groupby("Order_Status", as_index=False).agg(
        Orders=("Order Id", "count"),
        Net_Sales=("Net_Sales", "sum"),
        Profit=("Profit", "sum"),
    ).sort_values("Orders", ascending=False)
    status_summary["Order_Share_Pct"] = status_summary["Orders"] / total_orders * 100
    status_summary.to_csv(EDA_DIR / "order_status_summary.csv", index=False)

    # 2l. Seasonality (Month of Year & Day of Week) — note Market Wave Caveat!
    dow_ops = valid_orders.groupby(["Day_of_Week_Num", "Day_of_Week"], as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    ).sort_values("Day_of_Week_Num")
    dow_ops["Late_Rate_Valid_Pct"] = dow_ops["Late_Orders"] / dow_ops["Valid_Orders"] * 100
    dow_ops.to_csv(EDA_DIR / "dow_late_summary.csv", index=False)

    hour_ops = valid_orders.groupby("Order_Hour", as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
    )
    hour_ops["Late_Rate_Valid_Pct"] = hour_ops["Late_Orders"] / hour_ops["Valid_Orders"] * 100
    hour_ops.to_csv(EDA_DIR / "hour_late_summary.csv", index=False)

    # 2m. Shipping Mode x Region Matrix (for heatmap!)
    mode_reg = valid_orders.groupby(["Order_Region", "Shipping_Mode"], as_index=False).agg(
        Valid_Orders=("Order Id", "count"),
        Late_Orders=("Is_Late_Delivery", "sum"),
        Avg_Delay_Days=("Shipping_Delay_Days", "mean"),
    )
    mode_reg["Late_Rate_Valid_Pct"] = mode_reg["Late_Orders"] / mode_reg["Valid_Orders"] * 100
    mode_reg.to_csv(EDA_DIR / "region_x_mode_late.csv", index=False)

    # 2n. Market x Quarter Matrix (Sequential Recording Artifact Proof)
    mkt_q = pd.crosstab(df["Year Quarter"], df["Market"])
    mkt_q.to_csv(EDA_DIR / "market_x_quarter_rows.csv")

    # 2o. Real vs Scheduled Shipping Days Cross-Tab (Valid Orders)
    sla_ct = pd.crosstab(valid_orders["Shipping_Mode"], valid_orders["Actual_Shipping_Days"])
    sla_ct.to_csv(EDA_DIR / "shipping_mode_actual_days_crosstab.csv")

    # =======================================================================
    # 3. ROOT CAUSE MODELING (EXPLAINING LATE DELIVERY VARIANCE)
    # =======================================================================
    print("Running interpretable Root Cause models for Late Delivery (valid orders)...")
    model_df = valid_orders[[
        "Is_Late_Delivery", "Shipping_Mode", "Market", "Order_Region",
        "Customer_Segment", "Payment_Type", "Day_of_Week", "Order_Hour",
        "Items_In_Order", "Net_Sales", "Discount_Amount", "Is_Full_Basket",
    ]].copy()

    cat_features = ["Shipping_Mode", "Market", "Order_Region", "Customer_Segment", "Payment_Type", "Day_of_Week"]
    num_features = ["Order_Hour", "Items_In_Order", "Net_Sales", "Discount_Amount", "Is_Full_Basket"]

    X = model_df[cat_features + num_features]
    y = model_df["Is_Late_Delivery"].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    # Model A: Shipping Mode ONLY
    pipe_mode = Pipeline([
        ("prep", ColumnTransformer([("cat", OneHotEncoder(drop=None, handle_unknown="ignore"), ["Shipping_Mode"])])),
        ("clf", LogisticRegression(max_iter=500)),
    ])
    pipe_mode.fit(X_train[["Shipping_Mode"]], y_train)
    auc_mode_only = float(roc_auc_score(y_test, pipe_mode.predict_proba(X_test[["Shipping_Mode"]])[:, 1]))

    # Model B: Full feature set
    preproc = ColumnTransformer([
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cat_features),
        ("num", "passthrough", num_features),
    ])
    pipe_full = Pipeline([
        ("prep", preproc),
        ("clf", LogisticRegression(max_iter=1000, C=1.0)),
    ])
    pipe_full.fit(X_train, y_train)
    auc_full = float(roc_auc_score(y_test, pipe_full.predict_proba(X_test)[:, 1]))

    # Random Forest grouped feature importance
    rf = Pipeline([
        ("prep", ColumnTransformer([
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_features),
            ("num", "passthrough", num_features),
        ])),
        ("clf", RandomForestClassifier(n_estimators=120, max_depth=10, random_state=42, n_jobs=-1)),
    ])
    rf.fit(X_train, y_train)
    auc_rf = float(roc_auc_score(y_test, rf.predict_proba(X_test)[:, 1]))
    ohe_names = rf.named_steps["prep"].named_transformers_["cat"].get_feature_names_out(cat_features)
    all_names = list(ohe_names) + num_features
    importances = rf.named_steps["clf"].feature_importances_

    grouped_imp = {}
    for name, imp in zip(all_names, importances):
        group = name
        for cf in cat_features:
            if name.startswith(cf + "_"):
                group = cf
                break
        grouped_imp[group] = grouped_imp.get(group, 0.0) + float(imp)
    grouped_imp = dict(sorted(grouped_imp.items(), key=lambda kv: kv[1], reverse=True))

    # =======================================================================
    # 4. CHECK PROFITABILITY IMPACT IF FIRST/SECOND CLASS SLA REALIGNED
    # =======================================================================
    # Purely operational math (NOT invented revenue!): how many orders flip from
    # "Late" to "On Time" if SLA matches actual empirical delivery time!
    fc_late = int(ship_summary.loc[ship_summary["Shipping_Mode"] == "First Class", "Late_Orders"].iloc[0])
    sc_late = int(ship_summary.loc[ship_summary["Shipping_Mode"] == "Second Class", "Late_Orders"].iloc[0])
    sd_late = int(ship_summary.loc[ship_summary["Shipping_Mode"] == "Same Day", "Late_Orders"].iloc[0])
    std_late = int(ship_summary.loc[ship_summary["Shipping_Mode"] == "Standard Class", "Late_Orders"].iloc[0])

    # Delay distribution by shipping mode for exact SLA scenario analysis
    fc_2d = int(((valid_orders["Shipping_Mode"] == "First Class") & (valid_orders["Actual_Shipping_Days"] <= 2)).sum())
    sc_4d = int(((valid_orders["Shipping_Mode"] == "Second Class") & (valid_orders["Actual_Shipping_Days"] <= 4)).sum())
    fc_total = int((valid_orders["Shipping_Mode"] == "First Class").sum())
    sc_total = int((valid_orders["Shipping_Mode"] == "Second Class").sum())

    # Discount sensitivity check on Loss-Making items
    high_disc_loss = float(df.loc[(df["Discount Rate Source"] >= 0.16) & (df["Profit"] < 0), "Profit"].sum())
    all_loss_dollars = float(df.loc[df["Profit"] < 0, "Profit"].sum())

    # Summary JSON for downstream docs/slides
    eda_summary = {
        "dax_validation": dax_validation,
        "late_vs_ontime_valid": late_vs_ontime.round(4).to_dict(orient="records"),
        "late_vs_ontime_margin_ttest": {
            "t_stat": round(float(t_stat), 4),
            "p_value": round(float(p_val), 6),
            "significant_at_005": bool(p_val < 0.05),
        },
        "root_cause_models": {
            "logistic_auc_shipping_mode_only": round(auc_mode_only, 4),
            "logistic_auc_all_features": round(auc_full, 4),
            "random_forest_auc_all_features": round(auc_rf, 4),
            "incremental_auc_beyond_mode": round(auc_full - auc_mode_only, 4),
            "rf_grouped_feature_importance_pct": {k: round(v * 100, 2) for k, v in grouped_imp.items()},
        },
        "sla_scenario_simulation": {
            "current_late_orders_valid": late_orders_valid,
            "current_late_rate_pct": round(late_orders_valid / valid_orders_cnt * 100, 2),
            "first_class_valid_orders": fc_total,
            "first_class_actual_le_2_days": fc_2d,
            "first_class_late_current": fc_late,
            "second_class_valid_orders": sc_total,
            "second_class_actual_le_4_days": sc_4d,
            "second_class_late_current": sc_late,
            "same_day_late_current": sd_late,
            "standard_class_late_current": std_late,
            "late_orders_if_fc_2d_and_sc_4d": int(sd_late + std_late + (fc_total - fc_2d) + (sc_total - sc_4d)),
            "late_rate_if_fc_2d_and_sc_4d_pct": round((sd_late + std_late + (fc_total - fc_2d) + (sc_total - sc_4d)) / valid_orders_cnt * 100, 2),
        },
        "discount_loss_analysis": {
            "all_loss_items_dollars": round(all_loss_dollars, 2),
            "high_disc_16plus_loss_dollars": round(high_disc_loss, 2),
            "high_disc_share_of_losses_pct": round(high_disc_loss / all_loss_dollars * 100, 2),
        },
        "top_5_regions_by_rev": reg_summary.head(5)[["Market", "Order Region", "Net_Sales", "Profit", "Profit_Margin_Pct", "Late_Rate_Valid_Pct"]].round(2).to_dict(orient="records"),
        "bottom_3_regions_by_margin": reg_summary.sort_values("Profit_Margin_Pct").head(3)[["Market", "Order Region", "Net_Sales", "Profit", "Profit_Margin_Pct", "Late_Rate_Valid_Pct"]].round(2).to_dict(orient="records"),
        "top_3_regions_by_late_rate": reg_summary.sort_values("Late_Rate_Valid_Pct", ascending=False).head(3)[["Market", "Order Region", "Valid_Orders", "Late_Rate_Valid_Pct", "Avg_Delay_Days"]].round(2).to_dict(orient="records"),
        "loss_making_products": prod_summary[prod_summary["Profit"] < 0][["Product Id", "Product Name", "Category Display Name", "Items", "Net_Sales", "Profit", "Profit_Margin_Pct"]].round(2).to_dict(orient="records"),
    }

    with open(DOCS_DIR / "eda_rca_summary.json", "w", encoding="utf-8") as f:
        json.dump(eda_summary, f, indent=2)

    print("\n=== KEY VERIFIED DISCOVERIES ===")
    print(f"Valid Orders: {valid_orders_cnt:,} | Late: {late_orders_valid:,} ({late_orders_valid/valid_orders_cnt*100:.2f}%) | On-Time/Early: {ontime_early_valid:,} ({ontime_early_valid/valid_orders_cnt*100:.2f}%)")
    print(f"Logistic AUC (Shipping Mode ONLY): {auc_mode_only:.4f} vs ALL features: {auc_full:.4f} (gain: +{auc_full-auc_mode_only:.4f})")
    print(f"RF AUC: {auc_rf:.4f} | Feature Importance: {eda_summary['root_cause_models']['rf_grouped_feature_importance_pct']}")
    print(f"Late vs On-Time margin t-test: t={t_stat:.3f}, p={p_val:.4f} (significant={p_val<0.05})")
    print(f"SLA Reality Check: If FC SLA 1->2d & SC SLA 2->4d, reported Late Rate drops {eda_summary['sla_scenario_simulation']['current_late_rate_pct']}% -> {eda_summary['sla_scenario_simulation']['late_rate_if_fc_2d_and_sc_4d_pct']}%!")
    print("\nShipping Mode Summary:")
    print(ship_summary[["Shipping_Mode", "Valid_Orders", "Late_Orders", "Late_Rate_Valid_Pct", "Avg_Sched_Days", "Avg_Actual_Days", "Avg_Delay_Days"]].to_string(index=False))
    print("\nMarket Summary:")
    print(mkt_summary[["Market", "Net_Sales", "Profit", "Profit_Margin_Pct", "Valid_Orders", "Late_Rate_Valid_Pct"]].to_string(index=False))
    print("\nCustomer Segment Summary:")
    print(seg_summary[["Customer Segment", "Customers", "Orders", "Net_Sales", "Profit_Margin_Pct", "AOV", "Orders_Per_Customer", "Late_Rate_Valid_Pct"]].to_string(index=False))
    print("\nDiscount Bucket Summary:")
    print(disc_bucket.to_string(index=False))
    print("\nPayment / Fraud Summary:")
    print(pay_summary[["Payment_Type", "Orders", "Canceled_Orders", "Fraud_Orders", "Fraud_Rate_Pct", "Late_Rate_Valid_Pct"]].to_string(index=False))
    print("\nSaved all EDA CSVs and JSON successfully!")


if __name__ == "__main__":
    main()
