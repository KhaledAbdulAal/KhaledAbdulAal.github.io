"""
Phase 6: Generate Power BI Project (.pbip) TMDL Semantic Model & PBIR Skeleton
==============================================================================
Generates clean, editable TMDL files for:
  - database.tmdl
  - model.tmdl
  - relationships.tmdl
  - expressions.tmdl (pStarSchemaPath parameter)
  - tables/FactOrders.tmdl
  - tables/DimDate.tmdl (marked as Date table via dataCategory: Time)
  - tables/DimCustomer.tmdl
  - tables/DimProduct.tmdl
  - tables/DimGeography.tmdl
  - tables/DimShipping.tmdl
  - tables/_Measures.tmdl (all DAX measures with display folders & format strings)

And PBIR report metadata:
  - report.json, version.json, pages/pages.json + 5 page directories
  - copies SupplyChainEnterpriseTheme.json into StaticResources
"""

from pathlib import Path
import json
import shutil
import uuid

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
POWERBI_DIR = PROJECT_ROOT / "powerbi"
SM_DEF = POWERBI_DIR / "Supply_Chain_Analytics.SemanticModel" / "definition"
TABLES_DIR = SM_DEF / "tables"
REP_DEF = POWERBI_DIR / "Supply_Chain_Analytics.Report" / "definition"
PAGES_DIR = REP_DEF / "pages"
THEME_SRC = POWERBI_DIR / "SupplyChainEnterpriseTheme.json"
THEME_DST = POWERBI_DIR / "Supply_Chain_Analytics.Report" / "StaticResources" / "SharedResources" / "BaseThemes"

for d in [TABLES_DIR, PAGES_DIR, THEME_DST]:
    d.mkdir(parents=True, exist_ok=True)


def uid() -> str:
    return str(uuid.uuid4())


def write_tmdl(path: Path, text: str) -> None:
    path.write_text(text.strip() + "\n", encoding="utf-8")


def main() -> None:
    star_path = str((PROJECT_ROOT / "data" / "StarSchema").resolve()).replace("\\", "\\\\")
    star_path_raw = str((PROJECT_ROOT / "data" / "StarSchema").resolve())

    # 1. database.tmdl
    write_tmdl(
        SM_DEF / "database.tmdl",
        """
database
\tcompatibilityLevel: 1567
""",
    )

    # 2. expressions.tmdl (parameterized path to StarSchema CSV folder)
    write_tmdl(
        SM_DEF / "expressions.tmdl",
        f'''
expression pStarSchemaPath = "{star_path_raw}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
\tlineageTag: {uid()}
''',
    )

    # 3. model.tmdl
    write_tmdl(
        SM_DEF / "model.tmdl",
        """
model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdiscourageImplicitMeasures
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

ref table FactOrders
ref table DimDate
ref table DimCustomer
ref table DimProduct
ref table DimGeography
ref table DimShipping
ref table _Measures

ref cultureInfo en-US
""",
    )

    # 4. relationships.tmdl
    write_tmdl(
        SM_DEF / "relationships.tmdl",
        f"""
relationship {uid()}
\tfromColumn: FactOrders.'Order Date'
\ttoColumn: DimDate.Date

relationship {uid()}
\tisActive: false
\tfromColumn: FactOrders.'Shipping Date'
\ttoColumn: DimDate.Date

relationship {uid()}
\tfromColumn: FactOrders.'Customer Id'
\ttoColumn: DimCustomer.'Customer Id'

relationship {uid()}
\tfromColumn: FactOrders.'Product Id'
\ttoColumn: DimProduct.'Product Id'

relationship {uid()}
\tfromColumn: FactOrders.'Geography Key'
\ttoColumn: DimGeography.'Geography Key'

relationship {uid()}
\tfromColumn: FactOrders.'Shipping Key'
\ttoColumn: DimShipping.'Shipping Key'
""",
    )

    # Helper to format column block
    def col_block(name, dtype, fmt=None, hidden=False, sort_by=None, data_cat=None, summarize="none", is_key=False):
        qname = f"'{name}'" if " " in name or "-" in name else name
        lines = [f"\tcolumn {qname}", f"\t\tdataType: {dtype}"]
        if is_key:
            lines.append("\t\tisKey")
        if hidden:
            lines.append("\t\tisHidden")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        if data_cat:
            lines.append(f"\t\tdataCategory: {data_cat}")
        if sort_by:
            qs = f"'{sort_by}'" if " " in sort_by else sort_by
            lines.append(f"\t\tsortByColumn: {qs}")
        lines.append(f"\t\tlineageTag: {uid()}")
        lines.append(f"\t\tsummarizeBy: {summarize}")
        lines.append(f"\t\tsourceColumn: {name}")
        lines.append("")
        return "\n".join(lines)

    # 5. FactOrders.tmdl
    fact_cols_tmdl = "\n".join([
        col_block("Order Item Id", "int64", "0", hidden=True),
        col_block("Order Date", "dateTime", "Short Date", hidden=True),
        col_block("Shipping Date", "dateTime", "Short Date", hidden=True),
        col_block("Customer Id", "int64", "0", hidden=True),
        col_block("Product Id", "int64", "0", hidden=True),
        col_block("Geography Key", "int64", "0", hidden=True),
        col_block("Shipping Key", "int64", "0", hidden=True),
        col_block("Order Id", "int64", "0"),
        col_block("Order DateTime", "dateTime", "General Date"),
        col_block("Shipping DateTime", "dateTime", "General Date"),
        col_block("Order Status", "string"),
        col_block("Payment Type", "string"),
        col_block("Is Valid Order", "int64", "0", hidden=True),
        col_block("Is Shipped Order", "int64", "0", hidden=True),
        col_block("Is Late Delivery", "int64", "0", hidden=True),
        col_block("Is Profitable Item", "int64", "0", hidden=True),
        col_block("Actual Shipping Days", "int64", "0", hidden=True),
        col_block("Scheduled Shipping Days", "int64", "0", hidden=True),
        col_block("Shipping Delay Days", "int64", "0", hidden=True),
        col_block("Quantity", "int64", "#,##0", hidden=True),
        col_block("Unit Price", "double", "$#,##0.00", hidden=True),
        col_block("Gross Sales", "double", "$#,##0.00", hidden=True),
        col_block("Discount Amount", "double", "$#,##0.00", hidden=True),
        col_block("Net Sales", "double", "$#,##0.00", hidden=True),
        col_block("Profit", "double", "$#,##0.00", hidden=True),
        col_block("Discount Rate Source", "double", "0.00%", hidden=True),
        col_block("Profit Ratio Source", "double", "0.00%", hidden=True),
    ])
    write_tmdl(
        TABLES_DIR / "FactOrders.tmdl",
        f"""
table FactOrders
\tlineageTag: {uid()}

{fact_cols_tmdl}

\tpartition FactOrders = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(File.Contents(pStarSchemaPath & "\\FactOrders.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{{"Order Item Id", Int64.Type}}, {{"Order Date", type date}}, {{"Shipping Date", type date}}, {{"Customer Id", Int64.Type}}, {{"Product Id", Int64.Type}}, {{"Geography Key", Int64.Type}}, {{"Shipping Key", Int64.Type}}, {{"Order Id", Int64.Type}}, {{"Order DateTime", type datetime}}, {{"Shipping DateTime", type datetime}}, {{"Is Valid Order", Int64.Type}}, {{"Is Shipped Order", Int64.Type}}, {{"Is Late Delivery", Int64.Type}}, {{"Is Profitable Item", Int64.Type}}, {{"Actual Shipping Days", Int64.Type}}, {{"Scheduled Shipping Days", Int64.Type}}, {{"Shipping Delay Days", Int64.Type}}, {{"Quantity", Int64.Type}}, {{"Unit Price", type number}}, {{"Gross Sales", type number}}, {{"Discount Amount", type number}}, {{"Net Sales", type number}}, {{"Profit", type number}}, {{"Discount Rate Source", type number}}, {{"Profit Ratio Source", type number}}}}, "en-US")
\t\t\t\tin
\t\t\t\t    ChangedType
""",
    )

    # 6. DimDate.tmdl (marked as Date table)
    date_cols_tmdl = "\n".join([
        col_block("Date", "dateTime", "Short Date", is_key=True),
        col_block("Date Key", "int64", "0", hidden=True),
        col_block("Year", "int64", "0"),
        col_block("Quarter Number", "int64", "0", hidden=True),
        col_block("Quarter", "string", sort_by="Quarter Number"),
        col_block("Year Quarter", "string", sort_by="Year Quarter Sort"),
        col_block("Year Quarter Sort", "int64", "0", hidden=True),
        col_block("Month Number", "int64", "0", hidden=True),
        col_block("Month Name", "string", sort_by="Month Number"),
        col_block("Month Short", "string", sort_by="Month Number"),
        col_block("Year Month", "string", sort_by="Year Month Sort"),
        col_block("Year Month Sort", "int64", "0", hidden=True),
        col_block("Week of Year", "int64", "0"),
        col_block("Day of Month", "int64", "0"),
        col_block("Day of Week Number", "int64", "0", hidden=True),
        col_block("Day of Week Name", "string", sort_by="Day of Week Number"),
        col_block("Day of Week Short", "string", sort_by="Day of Week Number"),
        col_block("Is Weekend", "int64", "0"),
        col_block("Has Order Data", "int64", "0"),
        col_block("Is Full Basket Regime", "int64", "0"),
    ])
    write_tmdl(
        TABLES_DIR / "DimDate.tmdl",
        f"""
table DimDate
\tlineageTag: {uid()}
\tdataCategory: Time

{date_cols_tmdl}

\tpartition DimDate = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(File.Contents(pStarSchemaPath & "\\DimDate.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{{"Date", type date}}, {{"Date Key", Int64.Type}}, {{"Year", Int64.Type}}, {{"Quarter Number", Int64.Type}}, {{"Year Quarter Sort", Int64.Type}}, {{"Month Number", Int64.Type}}, {{"Year Month Sort", Int64.Type}}, {{"Week of Year", Int64.Type}}, {{"Day of Month", Int64.Type}}, {{"Day of Week Number", Int64.Type}}, {{"Is Weekend", Int64.Type}}, {{"Has Order Data", Int64.Type}}, {{"Is Full Basket Regime", Int64.Type}}}}, "en-US")
\t\t\t\tin
\t\t\t\t    ChangedType
""",
    )

    # 7. DimCustomer.tmdl
    cust_cols_tmdl = "\n".join([
        col_block("Customer Id", "int64", "0"),
        col_block("Customer First Name", "string"),
        col_block("Customer Last Name", "string"),
        col_block("Customer Full Name", "string"),
        col_block("Customer Segment", "string"),
        col_block("Customer Street", "string"),
        col_block("Customer City", "string", data_cat="City"),
        col_block("Customer State", "string", data_cat="StateOrProvince"),
        col_block("Customer Country", "string", data_cat="Country"),
        col_block("Customer Zipcode", "string", data_cat="PostalCode"),
    ])
    write_tmdl(
        TABLES_DIR / "DimCustomer.tmdl",
        f"""
table DimCustomer
\tlineageTag: {uid()}

{cust_cols_tmdl}

\tpartition DimCustomer = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(File.Contents(pStarSchemaPath & "\\DimCustomer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{{"Customer Id", Int64.Type}}, {{"Customer Zipcode", type text}}}}, "en-US")
\t\t\t\tin
\t\t\t\t    ChangedType
""",
    )

    # 8. DimProduct.tmdl
    prod_cols_tmdl = "\n".join([
        col_block("Product Id", "int64", "0"),
        col_block("Product Name", "string"),
        col_block("Category Id", "int64", "0", hidden=True),
        col_block("Category Name", "string"),
        col_block("Category Display Name", "string"),
        col_block("Department Id", "int64", "0", hidden=True),
        col_block("Department Name", "string"),
        col_block("List Price", "double", "$#,##0.00"),
    ])
    write_tmdl(
        TABLES_DIR / "DimProduct.tmdl",
        f"""
table DimProduct
\tlineageTag: {uid()}

{prod_cols_tmdl}

\tpartition DimProduct = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(File.Contents(pStarSchemaPath & "\\DimProduct.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{{"Product Id", Int64.Type}}, {{"Category Id", Int64.Type}}, {{"Department Id", Int64.Type}}, {{"List Price", type number}}}}, "en-US")
\t\t\t\tin
\t\t\t\t    ChangedType
""",
    )

    # 9. DimGeography.tmdl
    geo_cols_tmdl = "\n".join([
        col_block("Geography Key", "int64", "0", hidden=True),
        col_block("Market", "string"),
        col_block("Order Region", "string"),
        col_block("Order Country", "string", data_cat="Country"),
        col_block("Order State", "string", data_cat="StateOrProvince"),
        col_block("Order City", "string", data_cat="City"),
        col_block("Geo Display Name", "string"),
    ])
    write_tmdl(
        TABLES_DIR / "DimGeography.tmdl",
        f"""
table DimGeography
\tlineageTag: {uid()}

{geo_cols_tmdl}

\tpartition DimGeography = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(File.Contents(pStarSchemaPath & "\\DimGeography.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{{"Geography Key", Int64.Type}}}}, "en-US")
\t\t\t\tin
\t\t\t\t    ChangedType
""",
    )

    # 10. DimShipping.tmdl
    ship_cols_tmdl = "\n".join([
        col_block("Shipping Key", "int64", "0", hidden=True),
        col_block("Shipping Mode", "string", sort_by="Shipping Mode Sort"),
        col_block("Delivery Status", "string", sort_by="Delivery Status Sort"),
        col_block("Scheduled Shipping Days", "int64", "0"),
        col_block("Shipping Mode Sort", "int64", "0", hidden=True),
        col_block("Delivery Status Sort", "int64", "0", hidden=True),
        col_block("Shipping SLA Tier", "string"),
        col_block("Is Canceled Delivery", "int64", "0", hidden=True),
    ])
    write_tmdl(
        TABLES_DIR / "DimShipping.tmdl",
        f"""
table DimShipping
\tlineageTag: {uid()}

{ship_cols_tmdl}

\tpartition DimShipping = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(File.Contents(pStarSchemaPath & "\\DimShipping.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {{{{"Shipping Key", Int64.Type}}, {{"Scheduled Shipping Days", Int64.Type}}, {{"Shipping Mode Sort", Int64.Type}}, {{"Delivery Status Sort", Int64.Type}}, {{"Is Canceled Delivery", Int64.Type}}}}, "en-US")
\t\t\t\tin
\t\t\t\t    ChangedType
""",
    )

    # 11. _Measures.tmdl (full curated DAX measure suite!)
    measures = [
        ("Total Gross Sales", "SUM(FactOrders[Gross Sales])", "$#,##0.00", "01 Financial KPIs"),
        ("Total Discount Amount", "SUM(FactOrders[Discount Amount])", "$#,##0.00", "01 Financial KPIs"),
        ("Discount Rate %", "DIVIDE([Total Discount Amount], [Total Gross Sales], 0)", "0.00%", "01 Financial KPIs"),
        ("Total Net Sales", "SUM(FactOrders[Net Sales])", "$#,##0.00", "01 Financial KPIs"),
        ("Total Profit", "SUM(FactOrders[Profit])", "$#,##0.00", "01 Financial KPIs"),
        ("Profit Margin %", "DIVIDE([Total Profit], [Total Net Sales], 0)", "0.00%", "01 Financial KPIs"),
        ("Profit Margin on Gross %", "DIVIDE([Total Profit], [Total Gross Sales], 0)", "0.00%", "01 Financial KPIs"),
        ("Total Quantity Sold", "SUM(FactOrders[Quantity])", "#,##0", "01 Financial KPIs"),
        ("Total Order Items", "COUNTROWS(FactOrders)", "#,##0", "01 Financial KPIs"),
        ("Total Orders", "DISTINCTCOUNT(FactOrders[Order Id])", "#,##0", "01 Financial KPIs"),
        ("Valid Orders", "CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]), FactOrders[Is Valid Order] = 1)", "#,##0", "01 Financial KPIs"),
        ("Canceled & Fraud Orders", "CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]), FactOrders[Is Valid Order] = 0)", "#,##0", "01 Financial KPIs"),
        ("Valid Net Sales", "CALCULATE([Total Net Sales], FactOrders[Is Valid Order] = 1)", "$#,##0.00", "01 Financial KPIs"),
        ("Valid Profit", "CALCULATE([Total Profit], FactOrders[Is Valid Order] = 1)", "$#,##0.00", "01 Financial KPIs"),
        ("Valid Profit Margin %", "DIVIDE([Valid Profit], [Valid Net Sales], 0)", "0.00%", "01 Financial KPIs"),
        ("Canceled & Fraud Net Sales", "CALCULATE([Total Net Sales], FactOrders[Is Valid Order] = 0)", "$#,##0.00", "01 Financial KPIs"),
        ("Cancellation & Fraud Rate %", "DIVIDE([Canceled & Fraud Orders], [Total Orders], 0)", "0.00%", "01 Financial KPIs"),
        ("Average Order Value", "DIVIDE([Total Net Sales], [Total Orders], 0)", "$#,##0.00", "01 Financial KPIs"),
        ("Average Profit per Order", "DIVIDE([Total Profit], [Total Orders], 0)", "$#,##0.00", "01 Financial KPIs"),
        ("Avg Items per Order", "DIVIDE([Total Order Items], [Total Orders], 0)", "0.00", "01 Financial KPIs"),
        ("Loss-Making Items", "CALCULATE(COUNTROWS(FactOrders), FactOrders[Profit] < 0)", "#,##0", "01 Financial KPIs"),
        ("Loss-Making Items %", "DIVIDE([Loss-Making Items], [Total Order Items], 0)", "0.00%", "01 Financial KPIs"),
        ("Loss-Making Dollars", "CALCULATE([Total Profit], FactOrders[Profit] < 0)", "$#,##0.00", "01 Financial KPIs"),
        # Time Intelligence
        ("Net Sales PY", "CALCULATE([Total Net Sales], SAMEPERIODLASTYEAR(DimDate[Date]))", "$#,##0.00", "02 Time Intelligence"),
        ("Sales Growth YoY %", "VAR c = [Total Net Sales] VAR p = [Net Sales PY] RETURN IF(NOT ISBLANK(p) && p <> 0, DIVIDE(c - p, p))", "0.00%", "02 Time Intelligence"),
        ("Profit PY", "CALCULATE([Total Profit], SAMEPERIODLASTYEAR(DimDate[Date]))", "$#,##0.00", "02 Time Intelligence"),
        ("Profit Growth YoY %", "VAR c = [Total Profit] VAR p = [Profit PY] RETURN IF(NOT ISBLANK(p) && p <> 0, DIVIDE(c - p, p))", "0.00%", "02 Time Intelligence"),
        ("Net Sales YTD", "TOTALYTD([Total Net Sales], DimDate[Date])", "$#,##0.00", "02 Time Intelligence"),
        ("Net Sales by Ship Date", "CALCULATE([Total Net Sales], USERELATIONSHIP(FactOrders[Shipping Date], DimDate[Date]))", "$#,##0.00", "02 Time Intelligence"),
        # Operational
        ("Late Delivery Orders", "CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]), FactOrders[Is Valid Order] = 1, FactOrders[Is Late Delivery] = 1)", "#,##0", "03 Operational KPIs"),
        ("On-Time & Early Orders", "CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]), FactOrders[Is Valid Order] = 1, FactOrders[Is Late Delivery] = 0)", "#,##0", "03 Operational KPIs"),
        ("Late Delivery Rate %", "DIVIDE([Late Delivery Orders], [Valid Orders], 0)", "0.00%", "03 Operational KPIs"),
        ("On-Time Delivery Rate %", "DIVIDE([On-Time & Early Orders], [Valid Orders], 0)", "0.00%", "03 Operational KPIs"),
        ("Late Delivery Rate % (All Orders)", "DIVIDE(CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]), FactOrders[Is Late Delivery] = 1), [Total Orders], 0)", "0.00%", "03 Operational KPIs"),
        ("Avg Actual Shipping Days", "AVERAGEX(FILTER(SUMMARIZE(FactOrders, FactOrders[Order Id], \"V\", MAX(FactOrders[Is Valid Order]), \"D\", MAX(FactOrders[Actual Shipping Days])), [V] = 1), [D])", "0.00", "03 Operational KPIs"),
        ("Avg Scheduled Shipping Days", "AVERAGEX(FILTER(SUMMARIZE(FactOrders, FactOrders[Order Id], \"V\", MAX(FactOrders[Is Valid Order]), \"D\", MAX(FactOrders[Scheduled Shipping Days])), [V] = 1), [D])", "0.00", "03 Operational KPIs"),
        ("Avg Shipping Delay Days", "AVERAGEX(FILTER(SUMMARIZE(FactOrders, FactOrders[Order Id], \"V\", MAX(FactOrders[Is Valid Order]), \"D\", MAX(FactOrders[Shipping Delay Days])), [V] = 1), [D])", "0.00", "03 Operational KPIs"),
        ("Orders by Shipping Mode", "CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]), FactOrders[Is Valid Order] = 1)", "#,##0", "03 Operational KPIs"),
        ("Shipping Mode Share %", "DIVIDE([Orders by Shipping Mode], CALCULATE([Valid Orders], ALLSELECTED(DimShipping[Shipping Mode])), 0)", "0.00%", "03 Operational KPIs"),
        ("Net Sales on Late Orders", "CALCULATE([Total Net Sales], FactOrders[Is Valid Order] = 1, FactOrders[Is Late Delivery] = 1)", "$#,##0.00", "03 Operational KPIs"),
        ("Simulated Late Rate % (SLA Realigned)", "VAR t = FILTER(SUMMARIZE(FactOrders, FactOrders[Order Id], DimShipping[Shipping Mode], \"V\", MAX(FactOrders[Is Valid Order]), \"A\", MAX(FactOrders[Actual Shipping Days]), \"S\", MAX(FactOrders[Scheduled Shipping Days])), [V] = 1) VAR l = COUNTROWS(FILTER(t, [A] > SWITCH(DimShipping[Shipping Mode], \"First Class\", 2, \"Second Class\", 4, [S]))) RETURN DIVIDE(l, [Valid Orders], 0)", "0.00%", "03 Operational KPIs"),
        # Customer
        ("Total Customers", "DISTINCTCOUNT(FactOrders[Customer Id])", "#,##0", "04 Customer KPIs"),
        ("Revenue per Customer", "DIVIDE([Total Net Sales], [Total Customers], 0)", "$#,##0.00", "04 Customer KPIs"),
        ("Profit per Customer", "DIVIDE([Total Profit], [Total Customers], 0)", "$#,##0.00", "04 Customer KPIs"),
        ("Avg Orders per Customer", "DIVIDE([Total Orders], [Total Customers], 0)", "0.00", "04 Customer KPIs"),
        ("Repeat Customers", "COUNTROWS(FILTER(ADDCOLUMNS(VALUES(FactOrders[Customer Id]), \"C\", CALCULATE(DISTINCTCOUNT(FactOrders[Order Id]))), [C] >= 2))", "#,##0", "04 Customer KPIs"),
        ("Repeat Customer Rate %", "DIVIDE([Repeat Customers], [Total Customers], 0)", "0.00%", "04 Customer KPIs"),
        ("Customer Rank by Revenue", "RANKX(ALLSELECTED(DimCustomer[Customer Id]), [Total Net Sales], , DESC, DENSE)", "0", "04 Customer KPIs"),
        ("Top 10 Customers Revenue", "CALCULATE([Total Net Sales], TOPN(10, ALLSELECTED(DimCustomer[Customer Id]), [Total Net Sales], DESC))", "$#,##0.00", "04 Customer KPIs"),
        ("Top 10 Customers Net Sales", "VAR r = RANKX(ALLSELECTED(DimCustomer[Customer Full Name]), [Total Net Sales], , DESC, DENSE) RETURN IF(r <= 10, [Total Net Sales])", "$#,##0.00", "04 Customer KPIs"),
        ("Top 10 Customers Profit", "VAR r = RANKX(ALLSELECTED(DimCustomer[Customer Full Name]), [Total Net Sales], , DESC, DENSE) RETURN IF(r <= 10, [Total Profit])", "$#,##0.00", "04 Customer KPIs"),
        ("Top 10 Customers Orders", "VAR r = RANKX(ALLSELECTED(DimCustomer[Customer Full Name]), [Total Net Sales], , DESC, DENSE) RETURN IF(r <= 10, [Total Orders])", "#,##0", "04 Customer KPIs"),
        ("Top 10 Customers Margin %", "VAR r = RANKX(ALLSELECTED(DimCustomer[Customer Full Name]), [Total Net Sales], , DESC, DENSE) RETURN IF(r <= 10, [Profit Margin %])", "0.00%", "04 Customer KPIs"),
        ("Top 10 States Customers", "VAR r = RANKX(ALLSELECTED(DimCustomer[Customer State]), [Total Customers], , DESC, DENSE) RETURN IF(r <= 10, [Total Customers])", "#,##0", "04 Customer KPIs"),
        # Product & Category
        ("Total Products", "DISTINCTCOUNT(FactOrders[Product Id])", "#,##0", "05 Product KPIs"),
        ("Loss-Making Products", "COUNTROWS(FILTER(VALUES(DimProduct[Product Id]), CALCULATE([Total Profit]) < 0))", "#,##0", "05 Product KPIs"),
        ("Top 10 Products Net Sales", "VAR r = RANKX(ALLSELECTED(DimProduct[Product Name]), [Total Net Sales], , DESC, DENSE) RETURN IF(r <= 10, [Total Net Sales])", "$#,##0.00", "05 Product KPIs"),
        ("Top 10 Products Profit", "VAR r = RANKX(ALLSELECTED(DimProduct[Product Name]), [Total Profit], , DESC, DENSE) RETURN IF(r <= 10, [Total Profit])", "$#,##0.00", "05 Product KPIs"),
        ("Top 10 Categories Profit", "VAR r = RANKX(ALLSELECTED(DimProduct[Category Display Name]), [Total Profit], , DESC, DENSE) RETURN IF(r <= 10, [Total Profit])", "$#,##0.00", "05 Product KPIs"),
        ("Loss-Making Product Sales", "IF([Total Profit] < 0, [Total Net Sales])", "$#,##0.00", "05 Product KPIs"),
        ("Loss-Making Product Profit", "IF([Total Profit] < 0, [Total Profit])", "$#,##0.00", "05 Product KPIs"),
        ("Loss-Making Product Margin %", "IF([Total Profit] < 0, [Profit Margin %])", "0.00%", "05 Product KPIs"),
        ("Top 10 Regions Net Sales", "VAR r = RANKX(ALLSELECTED(DimGeography[Order Region]), [Total Net Sales], , DESC, DENSE) RETURN IF(r <= 10, [Total Net Sales])", "$#,##0.00", "05 Product KPIs"),
        ("Category Revenue Contribution %", "DIVIDE([Total Net Sales], CALCULATE([Total Net Sales], REMOVEFILTERS(DimProduct[Category Display Name], DimProduct[Category Name], DimProduct[Product Name])), 0)", "0.00%", "05 Product KPIs"),
        ("Category Profit Contribution %", "DIVIDE([Total Profit], CALCULATE([Total Profit], ALLSELECTED(DimProduct[Category Display Name])), 0)", "0.00%", "05 Product KPIs"),
        ("Region Revenue Share %", "DIVIDE([Total Net Sales], CALCULATE([Total Net Sales], ALLSELECTED(DimGeography)), 0)", "0.00%", "05 Product KPIs"),
        ("Product Margin Tier", "VAR m = [Profit Margin %] RETURN SWITCH(TRUE(), ISBLANK(m), \"No Sales\", m < 0, \"Loss-Making (<0%)\", m < 0.10, \"Low Margin (0-10%)\", m < 0.125, \"Core Margin (10-12.5%)\", \"High Margin (12.5%+)\")", None, "05 Product KPIs"),
        # Dynamic Titles & Formatting
        ("Dynamic Executive Title", "\"Executive Overview  |  \" & IF(HASONEVALUE(DimGeography[Order Region]), SELECTEDVALUE(DimGeography[Order Region]), \"All Regions\") & \"  •  \" & IF(HASONEVALUE(DimShipping[Shipping Mode]), SELECTEDVALUE(DimShipping[Shipping Mode]), \"All Shipping Modes\")", None, "06 Formatting & Titles"),
        ("Late Rate Status Color", "VAR r = [Late Delivery Rate %] RETURN SWITCH(TRUE(), r >= 0.70, \"#EF4444\", r >= 0.50, \"#F59E0B\", \"#10B981\")", None, "06 Formatting & Titles"),
    ]

    m_blocks = []
    for name, expr, fmt, folder in measures:
        lines = [f"\tmeasure '{name}' = {expr}"]
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        lines.append(f"\t\tdisplayFolder: {folder}")
        lines.append(f"\t\tlineageTag: {uid()}")
        m_blocks.append("\n".join(lines))

    write_tmdl(
        TABLES_DIR / "_Measures.tmdl",
        f"""
table _Measures
\tlineageTag: {uid()}

{chr(10).join(m_blocks)}

\tcolumn _Placeholder
\t\tdataType: string
\t\tisHidden
\t\tlineageTag: {uid()}
\t\tsummarizeBy: none
\t\tsourceColumn: _Placeholder

\tpartition _Measures = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = #table({{"_Placeholder"}}, {{}})
\t\t\t\tin
\t\t\t\t    Source
""",
    )

    # 12. Copy Theme + Write PBIR report metadata (5 interconnected pages)
    shutil.copy2(THEME_SRC, THEME_DST / "SupplyChainEnterpriseTheme.json")

    (REP_DEF / "version.json").write_text(
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        }, indent=2),
        encoding="utf-8",
    )

    (REP_DEF / "report.json").write_text(
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "SupplyChainEnterpriseTheme",
                    "reportVersionAtImport": "5.58",
                    "type": "SharedResources",
                }
            },
            "objects": {
                "section": [
                    {
                        "properties": {
                            "verticalAlignment": {"expr": {"Literal": {"Value": "'Top'"}}}
                        }
                    }
                ]
            },
            "resourcePackages": [],
            "settings": {
                "useStylableVisualContainerHeader": True,
                "exportDataMode": "AllowSummarized",
                "defaultFilterActionIsDataFilter": True,
                "useDefaultAggregateDisplayName": True,
            },
        }, indent=2),
        encoding="utf-8",
    )

    pages = [
        ("exec_overview", "Executive Overview"),
        ("shipping_logistics", "Shipping & Logistics"),
        ("product_profitability", "Product & Profitability"),
        ("customer_analytics", "Customer Analytics"),
        ("regional_performance", "Regional Performance"),
    ]
    page_ids = []
    for pid, display in pages:
        page_ids.append(pid)
        pdir = PAGES_DIR / pid
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / "page.json").write_text(
            json.dumps({
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
                "name": pid,
                "displayName": display,
                "displayOption": "FitToPage",
                "height": 720,
                "width": 1280,
            }, indent=2),
            encoding="utf-8",
        )

    (PAGES_DIR / "pages.json").write_text(
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": page_ids,
            "activePageName": page_ids[0],
        }, indent=2),
        encoding="utf-8",
    )

    print(f"Generated Power BI Project (.pbip) successfully with {len(measures)} DAX measures across 7 tables & 5 report pages!")


if __name__ == "__main__":
    main()
