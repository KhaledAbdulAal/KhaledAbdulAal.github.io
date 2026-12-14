"""
Step 2: Build Power BI Project (.pbip + TMDL Semantic Model + Classic Report),
Power BI Template (.pbit), Theme JSON, standalone Power Query M (.pq),
standalone DAX measures (.dax), and PowerShell launcher.
"""

import json
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PBI_DIR = ROOT / "powerbi"
THEME_DIR = PBI_DIR / "theme"
PQ_DIR = PBI_DIR / "power_query"
DAX_DIR = PBI_DIR / "dax"
RAW_XLSX_PATH = str(ROOT / "Coffee Shop Sales.xlsx")

SM_NAME = "Maven_Roasters_Coffee_Shop_Sales.SemanticModel"
REP_NAME = "Maven_Roasters_Coffee_Shop_Sales.Report"
SM_DIR = PBI_DIR / SM_NAME
SM_DEF_DIR = SM_DIR / "definition"
SM_TABLES_DIR = SM_DEF_DIR / "tables"
REP_DIR = PBI_DIR / REP_NAME
REP_RES_DIR = REP_DIR / "StaticResources" / "RegisteredResources"

for d in [PBI_DIR, THEME_DIR, PQ_DIR, DAX_DIR, SM_TABLES_DIR, REP_RES_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Custom Coffee Shop Theme JSON
# ---------------------------------------------------------------------------
COFFEE_THEME = {
    "name": "Maven Roasters Coffee Theme",
    "dataColors": [
        "#3B2F2F",  # Dark Coffee
        "#C68E4F",  # Caramel
        "#5C4033",  # Espresso
        "#8B5A2B",  # Roasted Walnut
        "#A67B5B",  # Cafe Au Lait
        "#D2B48C",  # Warm Tan
        "#6F4E37",  # Coffee Bean
        "#B8860B",  # Golden Crema
        "#4A3728",  # Dark Roast
        "#E8DCC8",  # Light Beige
    ],
    "background": "#F5F0E8",
    "foreground": "#3B2F2F",
    "tableAccent": "#C68E4F",
    "good": "#2E7D32",
    "neutral": "#C68E4F",
    "bad": "#B71C1C",
    "maximum": "#3B2F2F",
    "center": "#C68E4F",
    "minimum": "#E8DCC8",
    "null": "#D7CCC8",
    "textClasses": {
        "callout": {"fontSize": 26, "fontFace": "Segoe UI", "color": "#3B2F2F"},
        "title": {"fontSize": 13, "fontFace": "Segoe UI Semibold", "color": "#3B2F2F"},
        "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#3B2F2F"},
        "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": "#5C4033"},
    },
    "visualStyles": {
        "*": {
            "*": {
                "background": [{"color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": "#E8DCC8"}}, "radius": 8}],
                "dropShadow": [{"show": True, "color": {"solid": {"color": "#3B2F2F"}}, "position": "Outer", "preset": "BottomRight"}],
                "title": [
                    {
                        "show": True,
                        "fontColor": {"solid": {"color": "#3B2F2F"}},
                        "fontSize": 12,
                        "fontFamily": "Segoe UI",
                    }
                ],
                "visualHeader": [{"foreground": {"solid": {"color": "#5C4033"}}, "background": {"solid": {"color": "#F5F0E8"}}}],
            }
        },
        "page": {
            "*": {
                "background": [{"color": {"solid": {"color": "#F5F0E8"}}, "transparency": 0}],
                "outspace": [{"color": {"solid": {"color": "#E8DCC8"}}, "transparency": 0}],
            }
        },
        "card": {
            "*": {
                "labels": [{"color": {"solid": {"color": "#3B2F2F"}}, "fontSize": 24, "fontFamily": "Segoe UI"}],
                "categoryLabels": [{"color": {"solid": {"color": "#5C4033"}}, "fontSize": 10, "fontFamily": "Segoe UI"}],
            }
        },
        "slicer": {
            "*": {
                "header": [{"fontColor": {"solid": {"color": "#3B2F2F"}}, "fontSize": 10, "fontFamily": "Segoe UI"}],
                "items": [{"fontColor": {"solid": {"color": "#3B2F2F"}}, "background": {"solid": {"color": "#FFFFFF"}}}],
            }
        },
    },
}


# ---------------------------------------------------------------------------
# 2. Power Query M Expressions
# ---------------------------------------------------------------------------
M_PARAM_SOURCE = f'''"{RAW_XLSX_PATH}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'''

M_RAW_TRANSACTIONS = '''let
    Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),
    Transactions_Sheet = Source{[Item="Transactions",Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(Transactions_Sheet, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"transaction_id", Int64.Type},
        {"transaction_date", type date},
        {"transaction_time", type time},
        {"transaction_qty", Int64.Type},
        {"store_id", Int64.Type},
        {"store_location", type text},
        {"product_id", Int64.Type},
        {"unit_price", Currency.Type},
        {"product_category", type text},
        {"product_type", type text},
        {"product_detail", type text}
    }),
    TrimmedText = Table.TransformColumns(TypedColumns, {
        {"store_location", Text.Trim, type text},
        {"product_category", Text.Trim, type text},
        {"product_type", Text.Trim, type text},
        {"product_detail", Text.Trim, type text}
    }),
    ValidatedRows = Table.SelectRows(TrimmedText, each [transaction_id] <> null and [transaction_qty] > 0 and [unit_price] > 0),
    AddedRevenue = Table.AddColumn(ValidatedRows, "Revenue", each Number.Round([transaction_qty] * Number.From([unit_price]), 2), Currency.Type),
    AddedTimeKey = Table.AddColumn(AddedRevenue, "TimeKey", each Time.Hour([transaction_time]) * 100 + Time.Minute([transaction_time]), Int64.Type),
    RenamedColumns = Table.RenameColumns(AddedTimeKey, {
        {"transaction_id", "TransactionID"},
        {"transaction_date", "TransactionDate"},
        {"transaction_time", "TransactionTime"},
        {"transaction_qty", "TransactionQty"},
        {"store_id", "StoreID"},
        {"store_location", "StoreLocation"},
        {"product_id", "ProductID"},
        {"unit_price", "UnitPrice"},
        {"product_category", "ProductCategory"},
        {"product_type", "ProductType"},
        {"product_detail", "ProductDetail"}
    })
in
    RenamedColumns'''

M_FACT_SALES = '''let
    Source = RawTransactions,
    SelectedColumns = Table.SelectColumns(Source, {
        "TransactionID",
        "TransactionDate",
        "TransactionTime",
        "TimeKey",
        "StoreID",
        "ProductID",
        "TransactionQty",
        "UnitPrice",
        "Revenue"
    }),
    SortedRows = Table.Sort(SelectedColumns, {{"TransactionID", Order.Ascending}})
in
    SortedRows'''

M_DIM_DATE = '''let
    MinDate = List.Min(RawTransactions[TransactionDate]),
    MaxDate = List.Max(RawTransactions[TransactionDate]),
    DayCount = Duration.Days(MaxDate - MinDate) + 1,
    DateList = List.Dates(MinDate, DayCount, #duration(1, 0, 0, 0)),
    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    TypedDate = Table.TransformColumnTypes(DateTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNum = Table.AddColumn(AddYear, "QuarterNumber", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddQuarterNum, "Quarter", each "Q" & Text.From([QuarterNumber]), type text),
    AddMonthNum = Table.AddColumn(AddQuarter, "MonthNumber", each Date.Month([Date]), Int64.Type),
    AddMonthName = Table.AddColumn(AddMonthNum, "MonthName", each Date.MonthName([Date], "en-US"), type text),
    AddMonthShort = Table.AddColumn(AddMonthName, "MonthShort", each Text.Start([MonthName], 3), type text),
    AddYearMonth = Table.AddColumn(AddMonthShort, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),
    AddYearMonthSort = Table.AddColumn(AddYearMonth, "YearMonthSort", each [Year] * 100 + [MonthNumber], Int64.Type),
    AddDayOfMonth = Table.AddColumn(AddYearMonthSort, "DayOfMonth", each Date.Day([Date]), Int64.Type),
    AddDayName = Table.AddColumn(AddDayOfMonth, "DayName", each Date.DayOfWeekName([Date], "en-US"), type text),
    AddDayShort = Table.AddColumn(AddDayName, "DayShort", each Text.Start([DayName], 3), type text),
    AddDayNumber = Table.AddColumn(AddDayShort, "DayNumber", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type),
    AddWeekdayWeekend = Table.AddColumn(AddDayNumber, "WeekdayWeekend", each if [DayNumber] >= 6 then "Weekend" else "Weekday", type text),
    AddIsWeekend = Table.AddColumn(AddWeekdayWeekend, "IsWeekend", each if [DayNumber] >= 6 then 1 else 0, Int64.Type)
in
    AddIsWeekend'''

M_DIM_TIME = '''let
    MinuteList = {0..1439},
    BaseTable = Table.FromList(MinuteList, Splitter.SplitByNothing(), {"MinuteOfDay"}, null, ExtraValues.Error),
    AddHour = Table.AddColumn(BaseTable, "Hour", each Number.IntegerDivide([MinuteOfDay], 60), Int64.Type),
    AddMinute = Table.AddColumn(AddHour, "Minute", each Number.Mod([MinuteOfDay], 60), Int64.Type),
    AddTimeKey = Table.AddColumn(AddMinute, "TimeKey", each [Hour] * 100 + [Minute], Int64.Type),
    AddTimeValue = Table.AddColumn(AddTimeKey, "TimeValue", each #time([Hour], [Minute], 0), type time),
    AddHourLabel = Table.AddColumn(AddTimeValue, "HourLabel", each Time.ToText(#time([Hour], 0, 0), "hh:mm tt"), type text),
    AddHour24Label = Table.AddColumn(AddHourLabel, "Hour24Label", each Text.PadStart(Text.From([Hour]), 2, "0") & ":00", type text),
    AddTimePeriod = Table.AddColumn(AddHour24Label, "TimePeriod", each
        if [Hour] < 6 then "Late Night"
        else if [Hour] < 12 then "Morning"
        else if [Hour] < 17 then "Afternoon"
        else "Evening", type text),
    AddTimePeriodSort = Table.AddColumn(AddTimePeriod, "TimePeriodSort", each
        if [Hour] < 6 then 1
        else if [Hour] < 12 then 2
        else if [Hour] < 17 then 3
        else 4, Int64.Type),
    AddIsOperating = Table.AddColumn(AddTimePeriodSort, "IsOperatingHour", each if [Hour] >= 6 and [Hour] <= 20 then 1 else 0, Int64.Type),
    RemovedHelper = Table.RemoveColumns(AddIsOperating, {"MinuteOfDay"})
in
    RemovedHelper'''

M_DIM_PRODUCT = '''let
    Source = RawTransactions,
    SelectedColumns = Table.SelectColumns(Source, {"ProductID", "ProductCategory", "ProductType", "ProductDetail"}),
    DistinctProducts = Table.Distinct(SelectedColumns, {"ProductID"}),
    SortedProducts = Table.Sort(DistinctProducts, {{"ProductID", Order.Ascending}})
in
    SortedProducts'''

M_DIM_STORE = '''let
    Source = RawTransactions,
    SelectedColumns = Table.SelectColumns(Source, {"StoreID", "StoreLocation"}),
    DistinctStores = Table.Distinct(SelectedColumns, {"StoreID"}),
    AddedCity = Table.AddColumn(DistinctStores, "City", each "New York", type text),
    AddedState = Table.AddColumn(AddedCity, "State", each "NY", type text),
    AddedHours = Table.AddColumn(AddedState, "OperatingHours", each if [StoreID] = 3 then "7:00 AM - 7:59 PM" else "6:00 AM - 8:59 PM", type text),
    SortedStores = Table.Sort(AddedHours, {{"StoreID", Order.Ascending}})
in
    SortedStores'''

M_MEASURES = '''let
    Source = #table({"DummyColumn"}, {{1}}),
    RemovedDummy = Table.RemoveColumns(Source, {"DummyColumn"})
in
    RemovedDummy'''


# ---------------------------------------------------------------------------
# 3. DAX Measures Definitions
# ---------------------------------------------------------------------------
MEASURES = [
    # 01 Core KPIs
    {"name": "Total Revenue", "folder": "01 Core KPIs", "format": "\\$#,0.00", "expr": "SUM( FactSales[Revenue] )"},
    {"name": "Total Transactions", "folder": "01 Core KPIs", "format": "#,0", "expr": "COUNTROWS( FactSales )"},
    {"name": "Total Quantity Sold", "folder": "01 Core KPIs", "format": "#,0", "expr": "SUM( FactSales[TransactionQty] )"},
    {"name": "Average Transaction Value", "folder": "01 Core KPIs", "format": "\\$#,0.00", "expr": "DIVIDE( [Total Revenue], [Total Transactions], 0 )"},
    {"name": "Average Items per Transaction", "folder": "01 Core KPIs", "format": "0.00", "expr": "DIVIDE( [Total Quantity Sold], [Total Transactions], 0 )"},
    {"name": "Average Selling Price", "folder": "01 Core KPIs", "format": "\\$#,0.00", "expr": "DIVIDE( [Total Revenue], [Total Quantity Sold], 0 )"},
    {"name": "Active Days", "folder": "01 Core KPIs", "format": "#,0", "expr": "CALCULATE( DISTINCTCOUNT( FactSales[TransactionDate] ) )"},
    {"name": "Average Daily Revenue", "folder": "01 Core KPIs", "format": "\\$#,0.00", "expr": "DIVIDE( [Total Revenue], [Active Days], 0 )"},
    {"name": "Average Daily Transactions", "folder": "01 Core KPIs", "format": "#,0.0", "expr": "DIVIDE( [Total Transactions], [Active Days], 0 )"},
    # 02 Time Intelligence
    {"name": "Previous Month Revenue", "folder": "02 Time Intelligence", "format": "\\$#,0.00", "expr": "CALCULATE( [Total Revenue], DATEADD( DimDate[Date], -1, MONTH ) )"},
    {"name": "MoM Revenue Change", "folder": "02 Time Intelligence", "format": "\\$#,0.00;-\\$#,0.00;\\$0.00", "expr": "VAR CurrentRev = [Total Revenue]\nVAR PrevRev = [Previous Month Revenue]\nRETURN\nIF( NOT ISBLANK( CurrentRev ) && NOT ISBLANK( PrevRev ), CurrentRev - PrevRev )"},
    {"name": "MoM Revenue Growth %", "folder": "02 Time Intelligence", "format": "+0.0%;-0.0%;0.0%", "expr": "VAR CurrentRev = [Total Revenue]\nVAR PrevRev = [Previous Month Revenue]\nRETURN\nIF( NOT ISBLANK( CurrentRev ) && NOT ISBLANK( PrevRev ) && PrevRev <> 0, DIVIDE( CurrentRev - PrevRev, PrevRev ) )"},
    {"name": "Previous Month Transactions", "folder": "02 Time Intelligence", "format": "#,0", "expr": "CALCULATE( [Total Transactions], DATEADD( DimDate[Date], -1, MONTH ) )"},
    {"name": "MoM Transactions Growth %", "folder": "02 Time Intelligence", "format": "+0.0%;-0.0%;0.0%", "expr": "VAR CurrentTx = [Total Transactions]\nVAR PrevTx = [Previous Month Transactions]\nRETURN\nIF( NOT ISBLANK( CurrentTx ) && NOT ISBLANK( PrevTx ) && PrevTx <> 0, DIVIDE( CurrentTx - PrevTx, PrevTx ) )"},
    {"name": "Month-to-Date Revenue", "folder": "02 Time Intelligence", "format": "\\$#,0.00", "expr": "TOTALMTD( [Total Revenue], DimDate[Date] )"},
    {"name": "Running Total Revenue", "folder": "02 Time Intelligence", "format": "\\$#,0.00", "expr": "VAR MaxDate = MAX( DimDate[Date] )\nRETURN\nCALCULATE( [Total Revenue], FILTER( ALLSELECTED( DimDate[Date] ), DimDate[Date] <= MaxDate ) )"},
    # 03 Product Analysis
    {"name": "Product Revenue", "folder": "03 Product Analysis", "format": "\\$#,0.00", "expr": "CALCULATE( [Total Revenue] )"},
    {"name": "Product Quantity", "folder": "03 Product Analysis", "format": "#,0", "expr": "CALCULATE( [Total Quantity Sold] )"},
    {"name": "Product Revenue Contribution %", "folder": "03 Product Analysis", "format": "0.0%", "expr": "DIVIDE( [Total Revenue], CALCULATE( [Total Revenue], ALLSELECTED( DimProduct ) ), 0 )"},
    {"name": "Product Quantity Contribution %", "folder": "03 Product Analysis", "format": "0.0%", "expr": "DIVIDE( [Total Quantity Sold], CALCULATE( [Total Quantity Sold], ALLSELECTED( DimProduct ) ), 0 )"},
    {"name": "Product Revenue Rank", "folder": "03 Product Analysis", "format": "#,0", "expr": "IF( HASONEVALUE( DimProduct[ProductDetail] ), RANKX( ALLSELECTED( DimProduct[ProductDetail] ), [Total Revenue], , DESC, Dense ) )"},
    {"name": "Product Quantity Rank", "folder": "03 Product Analysis", "format": "#,0", "expr": "IF( HASONEVALUE( DimProduct[ProductDetail] ), RANKX( ALLSELECTED( DimProduct[ProductDetail] ), [Total Quantity Sold], , DESC, Dense ) )"},
    # 04 Store Analysis
    {"name": "Store Revenue", "folder": "04 Store Analysis", "format": "\\$#,0.00", "expr": "CALCULATE( [Total Revenue] )"},
    {"name": "Store Transactions", "folder": "04 Store Analysis", "format": "#,0", "expr": "CALCULATE( [Total Transactions] )"},
    {"name": "Store Revenue Contribution %", "folder": "04 Store Analysis", "format": "0.0%", "expr": "DIVIDE( [Total Revenue], CALCULATE( [Total Revenue], ALLSELECTED( DimStore ) ), 0 )"},
    {"name": "Average Revenue per Transaction by Store", "folder": "04 Store Analysis", "format": "\\$#,0.00", "expr": "CALCULATE( [Average Transaction Value] )"},
    {"name": "Store Revenue Rank", "folder": "04 Store Analysis", "format": "#,0", "expr": "IF( HASONEVALUE( DimStore[StoreLocation] ), RANKX( ALLSELECTED( DimStore[StoreLocation] ), [Total Revenue], , DESC, Dense ) )"},
    # 05 Dynamic Titles & Formatting
    {"name": "Dynamic Executive Title", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": '"Executive Overview | " & IF( ISFILTERED( DimStore[StoreLocation] ), CONCATENATEX( VALUES( DimStore[StoreLocation] ), DimStore[StoreLocation], ", " ), "All NYC Stores" ) & " | " & IF( ISFILTERED( DimDate[MonthName] ), CONCATENATEX( VALUES( DimDate[MonthName] ), DimDate[MonthName], ", ", DimDate[MonthNumber], ASC ), "Jan - Jun 2023" )'},
    {"name": "Dynamic Time Title", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": '"Sales & Time Analysis | " & IF( ISFILTERED( DimStore[StoreLocation] ), SELECTEDVALUE( DimStore[StoreLocation], "Selected Stores" ), "All Stores" ) & " (" & FORMAT( [Total Transactions], "#,##0" ) & " Tx)"'},
    {"name": "Dynamic Product Title", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": '"Product Performance | " & IF( ISFILTERED( DimProduct[ProductCategory] ), SELECTEDVALUE( DimProduct[ProductCategory], "Selected Categories" ), "All 9 Categories (80 SKUs)" )'},
    {"name": "Dynamic Store Title", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": '"Store Performance | Top Store: " & MAXX( TOPN( 1, VALUES( DimStore[StoreLocation] ), [Total Revenue], DESC ), DimStore[StoreLocation] )'},
    {"name": "MoM Growth Color", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": 'IF( [MoM Revenue Growth %] >= 0, "#2E7D32", "#B71C1C" )'},
    {"name": "MoM Growth Indicator", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": 'VAR g = [MoM Revenue Growth %]\nRETURN\nIF( ISBLANK( g ), "Base Month", IF( g >= 0, "▲ +" & FORMAT( g, "0.0%" ), "▼ " & FORMAT( g, "0.0%" ) ) )'},
    {"name": "Peak Hour Highlight Color", "folder": "05 Dynamic Titles & Formatting", "format": None, "expr": 'VAR PeakHr = MAXX( TOPN( 1, ALLSELECTED( DimTime[Hour] ), [Total Revenue], DESC ), DimTime[Hour] )\nRETURN\nIF( SELECTEDVALUE( DimTime[Hour] ) = PeakHr, "#C68E4F", "#5C4033" )'},
]


def write_standalone_pq_and_dax() -> None:
    """Write human-readable .pq and .dax files."""
    (PQ_DIR / "00_Parameters_and_RawTransactions.pq").write_text(
        f"// Parameter: SourceFilePath\n{M_PARAM_SOURCE}\n\n// Staging Query: RawTransactions (Load disabled)\n{M_RAW_TRANSACTIONS}\n",
        encoding="utf-8",
    )
    (PQ_DIR / "01_FactSales.pq").write_text(M_FACT_SALES + "\n", encoding="utf-8")
    (PQ_DIR / "02_DimDate.pq").write_text(M_DIM_DATE + "\n", encoding="utf-8")
    (PQ_DIR / "03_DimTime.pq").write_text(M_DIM_TIME + "\n", encoding="utf-8")
    (PQ_DIR / "04_DimProduct.pq").write_text(M_DIM_PRODUCT + "\n", encoding="utf-8")
    (PQ_DIR / "05_DimStore.pq").write_text(M_DIM_STORE + "\n", encoding="utf-8")
    (PQ_DIR / "06_MeasuresTable.pq").write_text(M_MEASURES + "\n", encoding="utf-8")

    dax_lines = [
        "// ============================================================================",
        "// Maven Roasters Coffee Shop Sales - Complete DAX Measures Catalog",
        "// Dedicated Table: _Measures",
        "// ============================================================================\n",
    ]
    current_folder = None
    for m in MEASURES:
        if m["folder"] != current_folder:
            current_folder = m["folder"]
            dax_lines.append(f"// --- {current_folder} ---")
        dax_lines.append(f"{m['name']} =\n{m['expr']}\n")
    (DAX_DIR / "all_measures.dax").write_text("\n".join(dax_lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# 4. Classic Power BI Report Layout Builder (Shared by .pbip and .pbit)
# ---------------------------------------------------------------------------
def _col_expr(entity: str, prop: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def _meas_expr(entity: str, prop: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def _visual_container(
    name: str,
    x: int,
    y: int,
    w: int,
    h: int,
    z: int,
    visual_type: str,
    projections: dict,
    from_entities: list,
    title: str = "",
    dynamic_title_measure: str = None,
    extra_objects: dict = None,
    filters: list = None,
) -> dict:
    select_items = []
    where_items = []
    data_transforms_selects = []

    for role, items in projections.items():
        for item in items:
            qref = item["queryRef"]
            expr = item["expr"]
            select_items.append({**expr, "Name": qref})
            data_transforms_selects.append(
                {
                    "displayName": item.get("displayName", qref.split(".")[-1]),
                    "queryMetadata": {"valueType": item.get("valueType", 0)},
                    "roles": {role: True},
                    "expr": expr,
                }
            )

    query_obj = {
        "Version": 2,
        "From": [{"Name": e["alias"], "Entity": e["entity"], "Type": 0} for e in from_entities],
        "Select": [],
    }
    alias_map = {e["entity"]: e["alias"] for e in from_entities}

    def remap_expr(ex: dict) -> dict:
        if "Column" in ex:
            ent = ex["Column"]["Expression"]["SourceRef"]["Entity"]
            return {"Column": {"Expression": {"SourceRef": {"Source": alias_map[ent]}}, "Property": ex["Column"]["Property"]}}
        if "Measure" in ex:
            ent = ex["Measure"]["Expression"]["SourceRef"]["Entity"]
            return {"Measure": {"Expression": {"SourceRef": {"Source": alias_map[ent]}}, "Property": ex["Measure"]["Property"]}}
        return ex

    for role, items in projections.items():
        for item in items:
            query_obj["Select"].append({**remap_expr(item["expr"]), "Name": item["queryRef"]})

    # Build simple projections dict expected by Power BI report layout
    proj_out = {}
    for role, items in projections.items():
        proj_out[role] = [{"queryRef": it["queryRef"], "active": True} for it in items]

    objects = {
        "general": [{"properties": {}}],
    }
    if title:
        title_props = {
            "show": {"expr": {"Literal": {"Value": "true"}}},
            "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}
            if not dynamic_title_measure
            else {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": dynamic_title_measure}}},
            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#3B2F2F'"}}}}},
            "fontSize": {"expr": {"Literal": {"Value": "12D"}}},
        }
        objects["title"] = [{"properties": title_props}]
    if extra_objects:
        objects.update(extra_objects)

    config = {
        "name": name,
        "layouts": [
            {
                "id": 0,
                "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
            }
        ],
        "singleVisual": {
            "visualType": visual_type,
            "projections": proj_out,
            "prototypeQuery": query_obj,
            "drillFilterOtherVisuals": True,
            "objects": objects,
        },
    }

    vc = {
        "x": float(x),
        "y": float(y),
        "z": float(z),
        "width": float(w),
        "height": float(h),
        "config": json.dumps(config),
        "filters": json.dumps(filters or []),
    }
    return vc


def _textbox_container(name: str, x: int, y: int, w: int, h: int, z: int, text: str, font_size: str = "18pt", color: str = "#FFFFFF", bg: str = "#3B2F2F") -> dict:
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}],
        "singleVisual": {
            "visualType": "textbox",
            "drillFilterOtherVisuals": True,
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": text,
                                            "textStyle": {
                                                "fontWeight": "bold",
                                                "fontFamily": "Segoe UI",
                                                "fontSize": font_size,
                                                "color": color,
                                            },
                                        }
                                    ]
                                }
                            ]
                        }
                    }
                ],
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": f"'{bg}'"}}}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        },
    }
    return {"x": float(x), "y": float(y), "z": float(z), "width": float(w), "height": float(h), "config": json.dumps(config), "filters": "[]"}


def _nav_button(name: str, x: int, y: int, w: int, h: int, z: int, label: str, target_section: str = None, bookmark_id: str = None, active: bool = False) -> dict:
    bg_hex = "#C68E4F" if active else "#5C4033"
    link_obj = {}
    if target_section:
        link_obj = {
            "show": {"expr": {"Literal": {"Value": "true"}}},
            "type": {"expr": {"Literal": {"Value": "'PageNavigation'"}}},
            "destination": {"expr": {"Literal": {"Value": f"'{target_section}'"}}},
        }
    elif bookmark_id:
        link_obj = {
            "show": {"expr": {"Literal": {"Value": "true"}}},
            "type": {"expr": {"Literal": {"Value": "'Bookmark'"}}},
            "bookmark": {"expr": {"Literal": {"Value": f"'{bookmark_id}'"}}},
        }
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}],
        "singleVisual": {
            "visualType": "actionButton",
            "drillFilterOtherVisuals": True,
            "objects": {
                "icon": [{"properties": {"shapeType": {"expr": {"Literal": {"Value": "'blank'"}}}}}],
                "text": [
                    {
                        "properties": {
                            "show": {"expr": {"Literal": {"Value": "true"}}},
                            "text": {"expr": {"Literal": {"Value": f"'{label}'"}}},
                            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                            "fontFamily": {"expr": {"Literal": {"Value": "'Segoe UI'"}}},
                            "fontSize": {"expr": {"Literal": {"Value": "10D"}}},
                        }
                    }
                ],
                "fill": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": f"'{bg_hex}'"}}}}}}}],
                "outline": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "vcVisualLink": [{"properties": link_obj}] if link_obj else [],
            },
        },
    }
    return {"x": float(x), "y": float(y), "z": float(z), "width": float(w), "height": float(h), "config": json.dumps(config), "filters": "[]"}


def _header_and_slicers(page_idx: int, page_prefix: str, header_title: str, dyn_measure: str = None) -> list:
    """Create uniform header bar, 4 page nav buttons, Reset Filters button, and 4 slicers (Date, Store, Category, Month)."""
    nav_specs = [
        ("Executive Overview", "ReportSectionExec"),
        ("Sales & Time", "ReportSectionTime"),
        ("Product Performance", "ReportSectionProduct"),
        ("Store Performance", "ReportSectionStore"),
    ]
    vcs = [
        _textbox_container(f"{page_prefix}_hdr", 0, 0, 1280, 48, 1, f"  MAVEN ROASTERS  |  {header_title}", "15pt", "#FFFFFF", "#3B2F2F"),
    ]
    for i, (lbl, sec) in enumerate(nav_specs):
        vcs.append(_nav_button(f"{page_prefix}_nav_{i}", 560 + i * 145, 8, 138, 32, 10 + i, lbl, target_section=sec, active=(i == page_idx)))
    vcs.append(_nav_button(f"{page_prefix}_reset", 1145, 8, 120, 32, 15, "Reset Filters", bookmark_id="BookmarkResetFilters", active=False))

    # Slicer strip at y=56, h=52
    vcs.append(
        _visual_container(
            f"{page_prefix}_slicer_date", 16, 56, 300, 52, 20, "slicer",
            {"Values": [{"queryRef": "DimDate.Date", "expr": _col_expr("DimDate", "Date")}]},
            [{"alias": "d", "entity": "DimDate"}],
            title="Date Range",
            extra_objects={"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Between'"}}}}}]},
        )
    )
    vcs.append(
        _visual_container(
            f"{page_prefix}_slicer_store", 328, 56, 300, 52, 21, "slicer",
            {"Values": [{"queryRef": "DimStore.StoreLocation", "expr": _col_expr("DimStore", "StoreLocation")}]},
            [{"alias": "s", "entity": "DimStore"}],
            title="Store Location",
            extra_objects={"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}]},
        )
    )
    vcs.append(
        _visual_container(
            f"{page_prefix}_slicer_cat", 640, 56, 300, 52, 22, "slicer",
            {"Values": [{"queryRef": "DimProduct.ProductCategory", "expr": _col_expr("DimProduct", "ProductCategory")}]},
            [{"alias": "p", "entity": "DimProduct"}],
            title="Product Category",
            extra_objects={"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}]},
        )
    )
    vcs.append(
        _visual_container(
            f"{page_prefix}_slicer_month", 952, 56, 312, 52, 23, "slicer",
            {"Values": [{"queryRef": "DimDate.MonthName", "expr": _col_expr("DimDate", "MonthName")}]},
            [{"alias": "d", "entity": "DimDate"}],
            title="Month",
            extra_objects={"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}]},
        )
    )
    if dyn_measure:
        vcs.append(
            _visual_container(
                f"{page_prefix}_dyn_title_card", 16, 114, 1248, 34, 24, "card",
                {"Values": [{"queryRef": f"_Measures.{dyn_measure}", "expr": _meas_expr("_Measures", dyn_measure)}]},
                [{"alias": "m", "entity": "_Measures"}],
            )
        )
    return vcs


def build_report_json() -> dict:
    # Page 1: Executive Overview
    p1_vcs = _header_and_slicers(0, "p1", "Executive Overview", "Dynamic Executive Title")
    kpi_defs = [
        ("Total Revenue", "Total Revenue"),
        ("Total Transactions", "Total Transactions"),
        ("Total Quantity Sold", "Total Quantity Sold"),
        ("Average Transaction Value", "Average Transaction Value"),
        ("MoM Revenue Growth %", "MoM Growth Indicator"),
    ]
    for idx, (lbl, meas) in enumerate(kpi_defs):
        p1_vcs.append(
            _visual_container(
                f"p1_kpi_{idx}", 16 + idx * 252, 156, 240, 92, 30 + idx, "card",
                {"Values": [{"queryRef": f"_Measures.{meas}", "expr": _meas_expr("_Measures", meas), "displayName": lbl}]},
                [{"alias": "m", "entity": "_Measures"}],
                title=lbl,
            )
        )
    # 4 Main Charts on Page 1
    p1_vcs.append(
        _visual_container(
            "p1_monthly_rev", 16, 258, 616, 218, 40, "lineClusteredColumnComboChart",
            {
                "Category": [{"queryRef": "DimDate.MonthName", "expr": _col_expr("DimDate", "MonthName")}],
                "ColumnY": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
                "LineY": [{"queryRef": "_Measures.MoM Revenue Growth %", "expr": _meas_expr("_Measures", "MoM Revenue Growth %")}],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "m", "entity": "_Measures"}],
            title="Monthly Revenue Trend & MoM Growth %",
        )
    )
    p1_vcs.append(
        _visual_container(
            "p1_rev_by_store", 648, 258, 616, 218, 41, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimStore.StoreLocation", "expr": _col_expr("DimStore", "StoreLocation")}],
                "Y": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
            },
            [{"alias": "s", "entity": "DimStore"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue by Store Location",
        )
    )
    p1_vcs.append(
        _visual_container(
            "p1_rev_by_cat", 16, 486, 616, 218, 42, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimProduct.ProductCategory", "expr": _col_expr("DimProduct", "ProductCategory")}],
                "Y": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue by Product Category",
        )
    )
    p1_vcs.append(
        _visual_container(
            "p1_rev_by_dow", 648, 486, 616, 218, 43, "clusteredColumnChart",
            {
                "Category": [{"queryRef": "DimDate.DayName", "expr": _col_expr("DimDate", "DayName")}],
                "Y": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue by Day of Week",
        )
    )

    # Page 2: Sales & Time Analysis
    p2_vcs = _header_and_slicers(1, "p2", "Sales & Time Analysis", "Dynamic Time Title")
    p2_vcs.append(
        _visual_container(
            "p2_rev_hour", 16, 156, 408, 260, 30, "lineClusteredColumnComboChart",
            {
                "Category": [{"queryRef": "DimTime.Hour24Label", "expr": _col_expr("DimTime", "Hour24Label")}],
                "ColumnY": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
                "LineY": [{"queryRef": "_Measures.Total Transactions", "expr": _meas_expr("_Measures", "Total Transactions")}],
            },
            [{"alias": "t", "entity": "DimTime"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue & Transactions by Hour",
        )
    )
    p2_vcs.append(
        _visual_container(
            "p2_dow", 436, 156, 408, 260, 31, "lineClusteredColumnComboChart",
            {
                "Category": [{"queryRef": "DimDate.DayName", "expr": _col_expr("DimDate", "DayName")}],
                "ColumnY": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
                "LineY": [{"queryRef": "_Measures.Total Transactions", "expr": _meas_expr("_Measures", "Total Transactions")}],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue & Transactions by Day of Week",
        )
    )
    p2_vcs.append(
        _visual_container(
            "p2_time_period", 856, 156, 408, 260, 32, "donutChart",
            {
                "Category": [{"queryRef": "DimTime.TimePeriod", "expr": _col_expr("DimTime", "TimePeriod")}],
                "Y": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
            },
            [{"alias": "t", "entity": "DimTime"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue Share by Time Period",
        )
    )
    p2_vcs.append(
        _visual_container(
            "p2_day_hour_heatmap", 16, 426, 540, 278, 33, "pivotTable",
            {
                "Rows": [{"queryRef": "DimDate.DayShort", "expr": _col_expr("DimDate", "DayShort")}],
                "Columns": [{"queryRef": "DimTime.Hour24Label", "expr": _col_expr("DimTime", "Hour24Label")}],
                "Values": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "t", "entity": "DimTime"}, {"alias": "m", "entity": "_Measures"}],
            title="Day x Hour Revenue Heatmap",
        )
    )
    p2_vcs.append(
        _visual_container(
            "p2_monthly_trend", 568, 426, 350, 278, 34, "areaChart",
            {
                "Category": [{"queryRef": "DimDate.MonthName", "expr": _col_expr("DimDate", "MonthName")}],
                "Y": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "m", "entity": "_Measures"}],
            title="Monthly Sales Trend",
        )
    )
    p2_vcs.append(
        _visual_container(
            "p2_wd_we", 930, 426, 334, 278, 35, "clusteredColumnChart",
            {
                "Category": [{"queryRef": "DimDate.WeekdayWeekend", "expr": _col_expr("DimDate", "WeekdayWeekend")}],
                "Y": [
                    {"queryRef": "_Measures.Average Daily Revenue", "expr": _meas_expr("_Measures", "Average Daily Revenue")},
                    {"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")},
                ],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "m", "entity": "_Measures"}],
            title="Weekday vs Weekend Comparison",
        )
    )

    # Page 3: Product Performance
    p3_vcs = _header_and_slicers(2, "p3", "Product Performance", "Dynamic Product Title")
    p3_vcs.append(
        _visual_container(
            "p3_cat_rev_qty", 16, 156, 408, 260, 30, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimProduct.ProductCategory", "expr": _col_expr("DimProduct", "ProductCategory")}],
                "Y": [
                    {"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")},
                    {"queryRef": "_Measures.Total Quantity Sold", "expr": _meas_expr("_Measures", "Total Quantity Sold")},
                ],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Revenue & Quantity by Category",
        )
    )
    p3_vcs.append(
        _visual_container(
            "p3_top10_rev", 436, 156, 408, 260, 31, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimProduct.ProductDetail", "expr": _col_expr("DimProduct", "ProductDetail")}],
                "Y": [{"queryRef": "_Measures.Product Revenue", "expr": _meas_expr("_Measures", "Product Revenue")}],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Top 10 Products by Revenue",
        )
    )
    p3_vcs.append(
        _visual_container(
            "p3_top10_qty", 856, 156, 408, 260, 32, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimProduct.ProductDetail", "expr": _col_expr("DimProduct", "ProductDetail")}],
                "Y": [{"queryRef": "_Measures.Product Quantity", "expr": _meas_expr("_Measures", "Product Quantity")}],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Top 10 Products by Quantity Sold",
        )
    )
    p3_vcs.append(
        _visual_container(
            "p3_bottom10_qty", 16, 426, 480, 278, 33, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimProduct.ProductDetail", "expr": _col_expr("DimProduct", "ProductDetail")}],
                "Y": [{"queryRef": "_Measures.Product Quantity", "expr": _meas_expr("_Measures", "Product Quantity")}],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Bottom 10 Products by Quantity Sold",
        )
    )
    p3_vcs.append(
        _visual_container(
            "p3_product_matrix", 508, 426, 756, 278, 34, "pivotTable",
            {
                "Rows": [
                    {"queryRef": "DimProduct.ProductCategory", "expr": _col_expr("DimProduct", "ProductCategory")},
                    {"queryRef": "DimProduct.ProductType", "expr": _col_expr("DimProduct", "ProductType")},
                    {"queryRef": "DimProduct.ProductDetail", "expr": _col_expr("DimProduct", "ProductDetail")},
                ],
                "Values": [
                    {"queryRef": "_Measures.Product Revenue", "expr": _meas_expr("_Measures", "Product Revenue")},
                    {"queryRef": "_Measures.Product Revenue Contribution %", "expr": _meas_expr("_Measures", "Product Revenue Contribution %")},
                    {"queryRef": "_Measures.Product Quantity", "expr": _meas_expr("_Measures", "Product Quantity")},
                    {"queryRef": "_Measures.Product Quantity Contribution %", "expr": _meas_expr("_Measures", "Product Quantity Contribution %")},
                    {"queryRef": "_Measures.Average Selling Price", "expr": _meas_expr("_Measures", "Average Selling Price")},
                ],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Product Performance Matrix (Drill: Category -> Type -> Detail)",
        )
    )

    # Page 4: Store Performance
    p4_vcs = _header_and_slicers(3, "p4", "Store Performance", "Dynamic Store Title")
    p4_vcs.append(
        _visual_container(
            "p4_store_scorecard", 16, 156, 616, 250, 30, "tableEx",
            {
                "Values": [
                    {"queryRef": "DimStore.StoreLocation", "expr": _col_expr("DimStore", "StoreLocation")},
                    {"queryRef": "_Measures.Store Revenue Rank", "expr": _meas_expr("_Measures", "Store Revenue Rank")},
                    {"queryRef": "_Measures.Store Revenue", "expr": _meas_expr("_Measures", "Store Revenue")},
                    {"queryRef": "_Measures.Store Revenue Contribution %", "expr": _meas_expr("_Measures", "Store Revenue Contribution %")},
                    {"queryRef": "_Measures.Store Transactions", "expr": _meas_expr("_Measures", "Store Transactions")},
                    {"queryRef": "_Measures.Average Revenue per Transaction by Store", "expr": _meas_expr("_Measures", "Average Revenue per Transaction by Store")},
                ]
            },
            [{"alias": "s", "entity": "DimStore"}, {"alias": "m", "entity": "_Measures"}],
            title="Store Ranking & Performance Summary (Right-click for Store Drill-Through)",
        )
    )
    p4_vcs.append(
        _visual_container(
            "p4_store_monthly", 648, 156, 616, 250, 31, "lineChart",
            {
                "Category": [{"queryRef": "DimDate.MonthName", "expr": _col_expr("DimDate", "MonthName")}],
                "Series": [{"queryRef": "DimStore.StoreLocation", "expr": _col_expr("DimStore", "StoreLocation")}],
                "Y": [{"queryRef": "_Measures.Store Revenue", "expr": _meas_expr("_Measures", "Store Revenue")}],
            },
            [{"alias": "d", "entity": "DimDate"}, {"alias": "s", "entity": "DimStore"}, {"alias": "m", "entity": "_Measures"}],
            title="Monthly Revenue by Store",
        )
    )
    p4_vcs.append(
        _visual_container(
            "p4_store_hourly", 16, 416, 616, 288, 32, "lineChart",
            {
                "Category": [{"queryRef": "DimTime.Hour24Label", "expr": _col_expr("DimTime", "Hour24Label")}],
                "Series": [{"queryRef": "DimStore.StoreLocation", "expr": _col_expr("DimStore", "StoreLocation")}],
                "Y": [{"queryRef": "_Measures.Store Revenue", "expr": _meas_expr("_Measures", "Store Revenue")}],
            },
            [{"alias": "t", "entity": "DimTime"}, {"alias": "s", "entity": "DimStore"}, {"alias": "m", "entity": "_Measures"}],
            title="Hourly Sales Comparison by Store",
        )
    )
    p4_vcs.append(
        _visual_container(
            "p4_store_cat_matrix", 648, 416, 616, 288, 33, "pivotTable",
            {
                "Rows": [{"queryRef": "DimProduct.ProductCategory", "expr": _col_expr("DimProduct", "ProductCategory")}],
                "Columns": [{"queryRef": "DimStore.StoreLocation", "expr": _col_expr("DimStore", "StoreLocation")}],
                "Values": [{"queryRef": "_Measures.Store Revenue", "expr": _meas_expr("_Measures", "Store Revenue")}],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "s", "entity": "DimStore"}, {"alias": "m", "entity": "_Measures"}],
            title="Product Category Performance by Store",
        )
    )

    # Page 5 (Hidden Drill-Through): Store Detail
    p5_vcs = [
        _textbox_container("p5_hdr", 0, 0, 1280, 48, 1, "  MAVEN ROASTERS  |  Store Drill-Through Detail", "15pt", "#FFFFFF", "#3B2F2F"),
        _nav_button("p5_back", 1145, 8, 120, 32, 10, "Back to Stores", target_section="ReportSectionStore"),
        _visual_container(
            "p5_store_card", 16, 64, 300, 100, 20, "card",
            {"Values": [{"queryRef": "_Measures.Store Revenue", "expr": _meas_expr("_Measures", "Store Revenue")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Selected Store Revenue",
        ),
        _visual_container(
            "p5_tx_card", 332, 64, 300, 100, 21, "card",
            {"Values": [{"queryRef": "_Measures.Store Transactions", "expr": _meas_expr("_Measures", "Store Transactions")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Selected Store Transactions",
        ),
        _visual_container(
            "p5_atv_card", 648, 64, 300, 100, 22, "card",
            {"Values": [{"queryRef": "_Measures.Average Revenue per Transaction by Store", "expr": _meas_expr("_Measures", "Average Revenue per Transaction by Store")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Store Average Transaction Value",
        ),
        _visual_container(
            "p5_share_card", 964, 64, 300, 100, 23, "card",
            {"Values": [{"queryRef": "_Measures.Store Revenue Contribution %", "expr": _meas_expr("_Measures", "Store Revenue Contribution %")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Store Revenue Share %",
        ),
        _visual_container(
            "p5_top_products", 16, 180, 1248, 520, 30, "clusteredBarChart",
            {
                "Category": [{"queryRef": "DimProduct.ProductDetail", "expr": _col_expr("DimProduct", "ProductDetail")}],
                "Y": [{"queryRef": "_Measures.Store Revenue", "expr": _meas_expr("_Measures", "Store Revenue")}],
            },
            [{"alias": "p", "entity": "DimProduct"}, {"alias": "m", "entity": "_Measures"}],
            title="Product Revenue Breakdown for Selected Store",
        ),
    ]

    # Page 6 (Hidden Tooltip): Sales Tooltip (320x240)
    p6_vcs = [
        _visual_container(
            "p6_tt_rev", 10, 10, 145, 70, 10, "card",
            {"Values": [{"queryRef": "_Measures.Total Revenue", "expr": _meas_expr("_Measures", "Total Revenue")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Revenue",
        ),
        _visual_container(
            "p6_tt_tx", 165, 10, 145, 70, 11, "card",
            {"Values": [{"queryRef": "_Measures.Total Transactions", "expr": _meas_expr("_Measures", "Total Transactions")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Transactions",
        ),
        _visual_container(
            "p6_tt_atv", 10, 90, 145, 70, 12, "card",
            {"Values": [{"queryRef": "_Measures.Average Transaction Value", "expr": _meas_expr("_Measures", "Average Transaction Value")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Avg Tx Value",
        ),
        _visual_container(
            "p6_tt_qty", 165, 90, 145, 70, 13, "card",
            {"Values": [{"queryRef": "_Measures.Total Quantity Sold", "expr": _meas_expr("_Measures", "Total Quantity Sold")}]},
            [{"alias": "m", "entity": "_Measures"}],
            title="Qty Sold",
        ),
    ]

    sections = [
        {
            "id": 0,
            "name": "ReportSectionExec",
            "displayName": "Executive Overview",
            "ordinal": 0,
            "width": 1280.0,
            "height": 720.0,
            "displayOption": 1,
            "visualContainers": p1_vcs,
            "config": "{}",
            "filters": "[]",
        },
        {
            "id": 1,
            "name": "ReportSectionTime",
            "displayName": "Sales & Time Analysis",
            "ordinal": 1,
            "width": 1280.0,
            "height": 720.0,
            "displayOption": 1,
            "visualContainers": p2_vcs,
            "config": "{}",
            "filters": "[]",
        },
        {
            "id": 2,
            "name": "ReportSectionProduct",
            "displayName": "Product Performance",
            "ordinal": 2,
            "width": 1280.0,
            "height": 720.0,
            "displayOption": 1,
            "visualContainers": p3_vcs,
            "config": "{}",
            "filters": "[]",
        },
        {
            "id": 3,
            "name": "ReportSectionStore",
            "displayName": "Store Performance",
            "ordinal": 3,
            "width": 1280.0,
            "height": 720.0,
            "displayOption": 1,
            "visualContainers": p4_vcs,
            "config": "{}",
            "filters": "[]",
        },
        {
            "id": 4,
            "name": "ReportSectionStoreDetail",
            "displayName": "Store Detail",
            "ordinal": 4,
            "width": 1280.0,
            "height": 720.0,
            "displayOption": 1,
            "visualContainers": p5_vcs,
            "config": json.dumps({"visibility": 1, "type": 1}),  # Hidden Drill-through page
            "filters": json.dumps([
                {
                    "name": "DrillThroughStoreFilter",
                    "expression": _col_expr("DimStore", "StoreLocation"),
                    "type": "Categorical",
                    "howCreated": 3,  # Drillthrough filter
                }
            ]),
        },
        {
            "id": 5,
            "name": "ReportSectionTooltip",
            "displayName": "Sales Tooltip",
            "ordinal": 5,
            "width": 320.0,
            "height": 240.0,
            "displayOption": 3,
            "visualContainers": p6_vcs,
            "config": json.dumps({"visibility": 1, "type": 2}),  # Hidden Tooltip page
            "filters": "[]",
        },
    ]

    report_config = {
        "version": "5.53",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU06", "version": "5.53", "type": 2},
            "customTheme": {"name": "CoffeeShopTheme.json", "version": "5.53", "type": 1},
        },
        "activeSectionIndex": 0,
        "bookmarks": [
            {
                "displayName": "Reset Filters",
                "name": "BookmarkResetFilters",
                "explorationState": {
                    "version": "1.3",
                    "activeSection": "ReportSectionExec",
                    "sections": {},
                },
                "options": {"targetVisualNames": [], "suppressActiveSection": True},
            }
        ],
        "defaultDrillFilterOtherVisuals": True,
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": 1},
    }

    return {
        "id": 0,
        "layoutOptimization": 0,
        "resourcePackages": [
            {
                "resourcePackage": {
                    "name": "RegisteredResources",
                    "type": 1,
                    "items": [{"type": 202, "path": "CoffeeShopTheme.json", "name": "CoffeeShopTheme.json"}],
                }
            }
        ],
        "sections": sections,
        "config": json.dumps(report_config),
        "pods": [],
    }


# ---------------------------------------------------------------------------
# 5. TMDL Semantic Model Writer (.pbip)
# ---------------------------------------------------------------------------
def write_pbip_project(report_layout: dict) -> None:
    pbip_manifest = {
        "version": "1.0",
        "artifacts": [{"report": {"path": REP_NAME}}],
        "settings": {"enableAutoRecovery": True},
    }
    (PBI_DIR / "Maven_Roasters_Coffee_Shop_Sales.pbip").write_text(json.dumps(pbip_manifest, indent=2), encoding="utf-8")

    # Report side
    pbir = {
        "version": "1.0",
        "datasetReference": {"byPath": {"path": f"../{SM_NAME}"}, "byConnection": None},
    }
    (REP_DIR / "definition.pbir").write_text(json.dumps(pbir, indent=2), encoding="utf-8")
    (REP_DIR / "report.json").write_text(json.dumps(report_layout, indent=2), encoding="utf-8")
    (REP_RES_DIR / "CoffeeShopTheme.json").write_text(json.dumps(COFFEE_THEME, indent=2), encoding="utf-8")
    (THEME_DIR / "CoffeeShopTheme.json").write_text(json.dumps(COFFEE_THEME, indent=2), encoding="utf-8")

    # Semantic Model side
    (SM_DIR / "definition.pbism").write_text(json.dumps({"version": "4.0", "settings": {}}, indent=2), encoding="utf-8")
    (SM_DEF_DIR / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1567\n", encoding="utf-8")
    (SM_DEF_DIR / "model.tmdl").write_text(
        """model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

ref table FactSales
ref table DimDate
ref table DimTime
ref table DimProduct
ref table DimStore
ref table _Measures
""",
        encoding="utf-8",
    )

    expressions_tmdl = (
        f"expression SourceFilePath = {M_PARAM_SOURCE}\n"
        f"\tlineageTag: {uuid.uuid4()}\n\n"
        "expression RawTransactions =\n"
        + "\n".join("\t" + line for line in M_RAW_TRANSACTIONS.splitlines())
        + f"\n\tlineageTag: {uuid.uuid4()}\n"
    )
    (SM_DEF_DIR / "expressions.tmdl").write_text(expressions_tmdl, encoding="utf-8")

    rels_tmdl = f"""relationship {uuid.uuid4()}
\tfromColumn: FactSales.TransactionDate
\ttoColumn: DimDate.Date

relationship {uuid.uuid4()}
\tfromColumn: FactSales.TimeKey
\ttoColumn: DimTime.TimeKey

relationship {uuid.uuid4()}
\tfromColumn: FactSales.ProductID
\ttoColumn: DimProduct.ProductID

relationship {uuid.uuid4()}
\tfromColumn: FactSales.StoreID
\ttoColumn: DimStore.StoreID
"""
    (SM_DEF_DIR / "relationships.tmdl").write_text(rels_tmdl, encoding="utf-8")

    def indent_m(m_code: str) -> str:
        return "\n".join("\t\t\t" + ln for ln in m_code.splitlines())

    # FactSales.tmdl
    (SM_TABLES_DIR / "FactSales.tmdl").write_text(
        f"""table FactSales
\tlineageTag: {uuid.uuid4()}

\tcolumn TransactionID
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: TransactionID

\tcolumn TransactionDate
\t\tdataType: dateTime
\t\tisHidden
\t\tformatString: yyyy-mm-dd
\t\tsummarizeBy: none
\t\tsourceColumn: TransactionDate

\tcolumn TransactionTime
\t\tdataType: dateTime
\t\tformatString: Long Time
\t\tsummarizeBy: none
\t\tsourceColumn: TransactionTime

\tcolumn TimeKey
\t\tdataType: int64
\t\tisHidden
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: TimeKey

\tcolumn StoreID
\t\tdataType: int64
\t\tisHidden
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: StoreID

\tcolumn ProductID
\t\tdataType: int64
\t\tisHidden
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: ProductID

\tcolumn TransactionQty
\t\tdataType: int64
\t\tformatString: #,0
\t\tsummarizeBy: sum
\t\tsourceColumn: TransactionQty

\tcolumn UnitPrice
\t\tdataType: decimal
\t\tformatString: \\$#,0.00
\t\tsummarizeBy: average
\t\tsourceColumn: UnitPrice

\tcolumn Revenue
\t\tdataType: decimal
\t\tformatString: \\$#,0.00
\t\tsummarizeBy: sum
\t\tsourceColumn: Revenue

\tpartition FactSales = m
\t\tmode: import
\t\tsource =
{indent_m(M_FACT_SALES)}
""",
        encoding="utf-8",
    )

    # DimDate.tmdl
    (SM_TABLES_DIR / "DimDate.tmdl").write_text(
        f"""table DimDate
\tlineageTag: {uuid.uuid4()}
\tdataCategory: Time

\tcolumn Date
\t\tdataType: dateTime
\t\tisKey
\t\tformatString: yyyy-mm-dd
\t\tsummarizeBy: none
\t\tsourceColumn: Date

\tcolumn Year
\t\tdataType: int64
\t\tformatString: 0
\t\tsummarizeBy: none
\t\tsourceColumn: Year

\tcolumn QuarterNumber
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: QuarterNumber

\tcolumn Quarter
\t\tdataType: string
\t\tsortByColumn: QuarterNumber
\t\tsummarizeBy: none
\t\tsourceColumn: Quarter

\tcolumn MonthNumber
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: MonthNumber

\tcolumn MonthName
\t\tdataType: string
\t\tsortByColumn: MonthNumber
\t\tsummarizeBy: none
\t\tsourceColumn: MonthName

\tcolumn MonthShort
\t\tdataType: string
\t\tsortByColumn: MonthNumber
\t\tsummarizeBy: none
\t\tsourceColumn: MonthShort

\tcolumn YearMonth
\t\tdataType: string
\t\tsortByColumn: YearMonthSort
\t\tsummarizeBy: none
\t\tsourceColumn: YearMonth

\tcolumn YearMonthSort
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: YearMonthSort

\tcolumn DayOfMonth
\t\tdataType: int64
\t\tsummarizeBy: none
\t\tsourceColumn: DayOfMonth

\tcolumn DayName
\t\tdataType: string
\t\tsortByColumn: DayNumber
\t\tsummarizeBy: none
\t\tsourceColumn: DayName

\tcolumn DayShort
\t\tdataType: string
\t\tsortByColumn: DayNumber
\t\tsummarizeBy: none
\t\tsourceColumn: DayShort

\tcolumn DayNumber
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: DayNumber

\tcolumn WeekdayWeekend
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: WeekdayWeekend

\tcolumn IsWeekend
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: IsWeekend

\tpartition DimDate = m
\t\tmode: import
\t\tsource =
{indent_m(M_DIM_DATE)}
""",
        encoding="utf-8",
    )

    # DimTime.tmdl
    (SM_TABLES_DIR / "DimTime.tmdl").write_text(
        f"""table DimTime
\tlineageTag: {uuid.uuid4()}

\tcolumn TimeKey
\t\tdataType: int64
\t\tisKey
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: TimeKey

\tcolumn TimeValue
\t\tdataType: dateTime
\t\tformatString: Long Time
\t\tsummarizeBy: none
\t\tsourceColumn: TimeValue

\tcolumn Hour
\t\tdataType: int64
\t\tsummarizeBy: none
\t\tsourceColumn: Hour

\tcolumn Minute
\t\tdataType: int64
\t\tsummarizeBy: none
\t\tsourceColumn: Minute

\tcolumn HourLabel
\t\tdataType: string
\t\tsortByColumn: Hour
\t\tsummarizeBy: none
\t\tsourceColumn: HourLabel

\tcolumn Hour24Label
\t\tdataType: string
\t\tsortByColumn: Hour
\t\tsummarizeBy: none
\t\tsourceColumn: Hour24Label

\tcolumn TimePeriod
\t\tdataType: string
\t\tsortByColumn: TimePeriodSort
\t\tsummarizeBy: none
\t\tsourceColumn: TimePeriod

\tcolumn TimePeriodSort
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: TimePeriodSort

\tcolumn IsOperatingHour
\t\tdataType: int64
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: IsOperatingHour

\tpartition DimTime = m
\t\tmode: import
\t\tsource =
{indent_m(M_DIM_TIME)}
""",
        encoding="utf-8",
    )

    # DimProduct.tmdl (with Product Hierarchy)
    (SM_TABLES_DIR / "DimProduct.tmdl").write_text(
        f"""table DimProduct
\tlineageTag: {uuid.uuid4()}

\tcolumn ProductID
\t\tdataType: int64
\t\tisKey
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: ProductID

\tcolumn ProductCategory
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: ProductCategory

\tcolumn ProductType
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: ProductType

\tcolumn ProductDetail
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: ProductDetail

\thierarchy 'Product Hierarchy'
\t\tlevel 'Product Category'
\t\t\tcolumn: ProductCategory
\t\tlevel 'Product Type'
\t\t\tcolumn: ProductType
\t\tlevel 'Product Detail'
\t\t\tcolumn: ProductDetail

\tpartition DimProduct = m
\t\tmode: import
\t\tsource =
{indent_m(M_DIM_PRODUCT)}
""",
        encoding="utf-8",
    )

    # DimStore.tmdl
    (SM_TABLES_DIR / "DimStore.tmdl").write_text(
        f"""table DimStore
\tlineageTag: {uuid.uuid4()}

\tcolumn StoreID
\t\tdataType: int64
\t\tisKey
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: StoreID

\tcolumn StoreLocation
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: StoreLocation

\tcolumn City
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: City

\tcolumn State
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: State

\tcolumn OperatingHours
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: OperatingHours

\tpartition DimStore = m
\t\tmode: import
\t\tsource =
{indent_m(M_DIM_STORE)}
""",
        encoding="utf-8",
    )

    # _Measures.tmdl
    meas_blocks = []
    for m in MEASURES:
        expr_lines = m["expr"].splitlines()
        if len(expr_lines) == 1:
            block = f"\tmeasure '{m['name']}' = {expr_lines[0]}"
        else:
            indented = "\n".join("\t\t" + ln for ln in expr_lines)
            block = f"\tmeasure '{m['name']}' =\n{indented}"
        if m["format"]:
            block += f"\n\t\tformatString: {m['format']}"
        block += f"\n\t\tdisplayFolder: {m['folder']}\n\t\tlineageTag: {uuid.uuid4()}"
        meas_blocks.append(block)

    (SM_TABLES_DIR / "_Measures.tmdl").write_text(
        f"""table _Measures
\tlineageTag: {uuid.uuid4()}

{chr(10).join(meas_blocks)}

\tpartition _Measures = m
\t\tmode: import
\t\tsource =
{indent_m(M_MEASURES)}
""",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# 6. Power BI Template (.pbit) Builder (TMSL DataModelSchema + Report/Layout)
# ---------------------------------------------------------------------------
def build_pbit_file(report_layout: dict) -> Path:
    def col(name: str, dtype: str, **kwargs) -> dict:
        c = {"name": name, "dataType": dtype, "sourceColumn": name, "summarizeBy": kwargs.pop("summarizeBy", "none")}
        c.update(kwargs)
        return c

    tmsl_measures = []
    for m in MEASURES:
        obj = {"name": m["name"], "expression": m["expr"], "displayFolder": m["folder"]}
        if m["format"]:
            obj["formatString"] = m["format"]
        tmsl_measures.append(obj)

    data_model_schema = {
        "name": "Maven_Roasters_Coffee_Shop_Sales",
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "expressions": [
                {"name": "SourceFilePath", "kind": "m", "expression": M_PARAM_SOURCE},
                {"name": "RawTransactions", "kind": "m", "expression": M_RAW_TRANSACTIONS},
            ],
            "tables": [
                {
                    "name": "FactSales",
                    "columns": [
                        col("TransactionID", "int64", formatString="0"),
                        col("TransactionDate", "dateTime", isHidden=True, formatString="yyyy-mm-dd"),
                        col("TransactionTime", "dateTime", formatString="Long Time"),
                        col("TimeKey", "int64", isHidden=True, formatString="0"),
                        col("StoreID", "int64", isHidden=True, formatString="0"),
                        col("ProductID", "int64", isHidden=True, formatString="0"),
                        col("TransactionQty", "int64", summarizeBy="sum", formatString="#,0"),
                        col("UnitPrice", "decimal", summarizeBy="average", formatString="\\$#,0.00"),
                        col("Revenue", "decimal", summarizeBy="sum", formatString="\\$#,0.00"),
                    ],
                    "partitions": [{"name": "FactSales", "mode": "import", "source": {"type": "m", "expression": M_FACT_SALES}}],
                },
                {
                    "name": "DimDate",
                    "dataCategory": "Time",
                    "columns": [
                        col("Date", "dateTime", isKey=True, formatString="yyyy-mm-dd"),
                        col("Year", "int64", formatString="0"),
                        col("QuarterNumber", "int64", isHidden=True),
                        col("Quarter", "string", sortByColumn="QuarterNumber"),
                        col("MonthNumber", "int64", isHidden=True),
                        col("MonthName", "string", sortByColumn="MonthNumber"),
                        col("MonthShort", "string", sortByColumn="MonthNumber"),
                        col("YearMonth", "string", sortByColumn="YearMonthSort"),
                        col("YearMonthSort", "int64", isHidden=True),
                        col("DayOfMonth", "int64"),
                        col("DayName", "string", sortByColumn="DayNumber"),
                        col("DayShort", "string", sortByColumn="DayNumber"),
                        col("DayNumber", "int64", isHidden=True),
                        col("WeekdayWeekend", "string"),
                        col("IsWeekend", "int64", isHidden=True),
                    ],
                    "partitions": [{"name": "DimDate", "mode": "import", "source": {"type": "m", "expression": M_DIM_DATE}}],
                },
                {
                    "name": "DimTime",
                    "columns": [
                        col("TimeKey", "int64", isKey=True, isHidden=True),
                        col("TimeValue", "dateTime", formatString="Long Time"),
                        col("Hour", "int64"),
                        col("Minute", "int64"),
                        col("HourLabel", "string", sortByColumn="Hour"),
                        col("Hour24Label", "string", sortByColumn="Hour"),
                        col("TimePeriod", "string", sortByColumn="TimePeriodSort"),
                        col("TimePeriodSort", "int64", isHidden=True),
                        col("IsOperatingHour", "int64", isHidden=True),
                    ],
                    "partitions": [{"name": "DimTime", "mode": "import", "source": {"type": "m", "expression": M_DIM_TIME}}],
                },
                {
                    "name": "DimProduct",
                    "columns": [
                        col("ProductID", "int64", isKey=True, isHidden=True),
                        col("ProductCategory", "string"),
                        col("ProductType", "string"),
                        col("ProductDetail", "string"),
                    ],
                    "hierarchies": [
                        {
                            "name": "Product Hierarchy",
                            "levels": [
                                {"name": "Product Category", "ordinal": 0, "column": "ProductCategory"},
                                {"name": "Product Type", "ordinal": 1, "column": "ProductType"},
                                {"name": "Product Detail", "ordinal": 2, "column": "ProductDetail"},
                            ],
                        }
                    ],
                    "partitions": [{"name": "DimProduct", "mode": "import", "source": {"type": "m", "expression": M_DIM_PRODUCT}}],
                },
                {
                    "name": "DimStore",
                    "columns": [
                        col("StoreID", "int64", isKey=True, isHidden=True),
                        col("StoreLocation", "string"),
                        col("City", "string"),
                        col("State", "string"),
                        col("OperatingHours", "string"),
                    ],
                    "partitions": [{"name": "DimStore", "mode": "import", "source": {"type": "m", "expression": M_DIM_STORE}}],
                },
                {
                    "name": "_Measures",
                    "columns": [],
                    "measures": tmsl_measures,
                    "partitions": [{"name": "_Measures", "mode": "import", "source": {"type": "m", "expression": M_MEASURES}}],
                },
            ],
            "relationships": [
                {"name": "FactSales_DimDate", "fromTable": "FactSales", "fromColumn": "TransactionDate", "toTable": "DimDate", "toColumn": "Date"},
                {"name": "FactSales_DimTime", "fromTable": "FactSales", "fromColumn": "TimeKey", "toTable": "DimTime", "toColumn": "TimeKey"},
                {"name": "FactSales_DimProduct", "fromTable": "FactSales", "fromColumn": "ProductID", "toTable": "DimProduct", "toColumn": "ProductID"},
                {"name": "FactSales_DimStore", "fromTable": "FactSales", "fromColumn": "StoreID", "toTable": "DimStore", "toColumn": "StoreID"},
            ],
        },
    }

    content_types_xml = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json" />
  <Override PartName="/Version" ContentType="" />
  <Override PartName="/DataModelSchema" ContentType="" />
  <Override PartName="/DiagramLayout" ContentType="" />
  <Override PartName="/Report/Layout" ContentType="" />
  <Override PartName="/Settings" ContentType="" />
  <Override PartName="/Metadata" ContentType="" />
  <Override PartName="/SecurityBindings" ContentType="" />
</Types>"""

    metadata_json = {
        "Version": 3,
        "AutoCreatedRelationships": [],
        "CreatedFrom": "Cloud",
        "CreatedFromRelease": "2024.06",
    }
    settings_json = {
        "Version": 4,
        "ReportSettings": {},
        "QueriesSettings": {"TypeDetectionEnabled": True, "RelationshipImportEnabled": False},
    }
    diagram_layout = {
        "version": 1.1,
        "diagrams": [
            {
                "ordinal": 0,
                "scrollPosition": {"x": 0, "y": 0},
                "nodes": [
                    {"location": {"x": 420, "y": 220}, "nodeIndex": "FactSales", "size": {"height": 240, "width": 220}},
                    {"location": {"x": 80, "y": 60}, "nodeIndex": "DimDate", "size": {"height": 220, "width": 200}},
                    {"location": {"x": 80, "y": 340}, "nodeIndex": "DimTime", "size": {"height": 200, "width": 200}},
                    {"location": {"x": 760, "y": 60}, "nodeIndex": "DimProduct", "size": {"height": 180, "width": 200}},
                    {"location": {"x": 760, "y": 340}, "nodeIndex": "DimStore", "size": {"height": 160, "width": 200}},
                    {"location": {"x": 420, "y": 20}, "nodeIndex": "_Measures", "size": {"height": 140, "width": 220}},
                ],
                "name": "All tables",
                "zoomValue": 100.0,
            }
        ],
    }

    pbit_path = PBI_DIR / "Maven_Roasters_Coffee_Shop_Sales.pbit"
    with zipfile.ZipFile(pbit_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types_xml.encode("utf-8"))
        z.writestr("Version", "1.28".encode("utf-16-le"))
        z.writestr("DataModelSchema", json.dumps(data_model_schema).encode("utf-16-le"))
        z.writestr("Report/Layout", json.dumps(report_layout).encode("utf-16-le"))
        z.writestr("Report/StaticResources/RegisteredResources/CoffeeShopTheme.json", json.dumps(COFFEE_THEME, indent=2).encode("utf-8"))
        z.writestr("Metadata", json.dumps(metadata_json).encode("utf-16-le"))
        z.writestr("Settings", json.dumps(settings_json).encode("utf-16-le"))
        z.writestr("DiagramLayout", json.dumps(diagram_layout).encode("utf-16-le"))
        z.writestr("SecurityBindings", b"")

    return pbit_path


def write_launcher_ps1() -> None:
    ps1 = """# Opens the Maven Roasters Power BI Template (.pbit) in Power BI Desktop.
# Once loaded, press Ctrl+S (File -> Save As) to save Maven_Roasters_Coffee_Shop_Sales.pbix.

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pbitPath = Join-Path $scriptDir "Maven_Roasters_Coffee_Shop_Sales.pbit"
$pbipPath = Join-Path $scriptDir "Maven_Roasters_Coffee_Shop_Sales.pbip"

$pbiExe = Get-Command "PBIDesktopStore.exe" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $pbiExe) {
    $fallback = "$env:ProgramFiles\\Microsoft Power BI Desktop\\bin\\PBIDesktop.exe"
    if (Test-Path $fallback) { $pbiExe = $fallback }
}

Write-Host "Power BI Template: $pbitPath" -ForegroundColor Cyan
Write-Host "Power BI Project : $pbipPath" -ForegroundColor Cyan

if ($pbiExe) {
    Write-Host "Launching Power BI Desktop ($pbiExe)..." -ForegroundColor Green
    Start-Process -FilePath $pbiExe -ArgumentList "`"$pbitPath`""
    Write-Host "Tip: Confirm the SourceFilePath parameter points to Coffee Shop Sales.xlsx, click Load, then File -> Save As (.pbix)." -ForegroundColor Yellow
} else {
    Write-Warning "Power BI Desktop executable not found in PATH. Open $pbitPath manually."
}
"""
    (PBI_DIR / "Open_in_PowerBI.ps1").write_text(ps1, encoding="utf-8")


def main() -> None:
    write_standalone_pq_and_dax()
    report_layout = build_report_json()
    write_pbip_project(report_layout)
    pbit_path = build_pbit_file(report_layout)
    write_launcher_ps1()
    print(f"Built Power BI Project (.pbip) in {PBI_DIR}")
    print(f"Built Power BI Template (.pbit) at {pbit_path}")
    print(f"Built {len(MEASURES)} DAX measures and 7 Power Query M scripts.")


if __name__ == "__main__":
    main()
