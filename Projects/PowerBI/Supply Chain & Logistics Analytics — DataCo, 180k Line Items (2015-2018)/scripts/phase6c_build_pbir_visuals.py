"""
Phase 6c: Populate All 5 Power BI Report Pages with Live PBIR Visuals
======================================================================
Generates schema-valid PBIR visual.json files (visualContainer/2.0.0) under:
  powerbi/Supply_Chain_Analytics.Report/definition/pages/<page_id>/visuals/<id>/visual.json

Also includes strict built-in verification checking:
  1. Valid JSON & exact $schema on every visual.json
  2. Every referenced (Entity, Property) exists verbatim in TMDL tables
  3. Zero bounding-box overlaps among non-header visuals on every page
  4. All visuals fit strictly within 0..1280 x 0..720
"""

from pathlib import Path
import json
import re
import shutil
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
POWERBI_DIR = PROJECT_ROOT / "powerbi"
TABLES_DIR = POWERBI_DIR / "Supply_Chain_Analytics.SemanticModel" / "definition" / "tables"
PAGES_DIR = POWERBI_DIR / "Supply_Chain_Analytics.Report" / "definition" / "pages"

SCHEMA_URL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json"


# ---------------------------------------------------------------------------
# Field / Literal / Container Object Builders
# ---------------------------------------------------------------------------
def lit(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def solid_color(hex_code: str) -> dict:
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hex_code}'"}}}}}


def col_proj(entity: str, prop: str, active: bool = True) -> dict:
    p = {
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if active:
        p["active"] = True
    return p


def meas_proj(entity: str, prop: str) -> dict:
    return {
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }


def sort_desc(entity: str, prop: str, is_measure: bool = True) -> dict:
    kind = "Measure" if is_measure else "Column"
    return {
        "sort": [
            {
                "field": {
                    kind: {
                        "Expression": {"SourceRef": {"Entity": entity}},
                        "Property": prop,
                    }
                },
                "direction": "Descending",
            }
        ],
        "isDefaultSort": True,
    }


def card_container_objects(title: str, show_title: bool = True, bg_hex: str = "#FFFFFF", border_hex: str = "#E2E8F0") -> dict:
    objs = {
        "background": [
            {
                "properties": {
                    "show": lit("true"),
                    "color": solid_color(bg_hex),
                    "transparency": lit("0D"),
                }
            }
        ],
        "border": [
            {
                "properties": {
                    "show": lit("true"),
                    "color": solid_color(border_hex),
                    "radius": lit("8D"),
                }
            }
        ],
        "dropShadow": [{"properties": {"show": lit("false")}}],
    }
    if show_title and title:
        escaped = title.replace("'", "''")
        objs["title"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{escaped}'"),
                    "fontColor": solid_color("#0F172A"),
                    "fontFamily": lit("'Segoe UI Semibold'"),
                    "fontSize": lit("11D"),
                    "alignment": lit("'left'"),
                }
            }
        ]
    else:
        objs["title"] = [{"properties": {"show": lit("false")}}]
    return objs


def make_visual(vid: str, x: float, y: float, w: float, h: float, z: int, tab: int, visual_body: dict) -> dict:
    return {
        "$schema": SCHEMA_URL,
        "name": vid,
        "position": {
            "x": x,
            "y": y,
            "z": z,
            "height": h,
            "width": w,
            "tabOrder": tab,
        },
        "visual": visual_body,
    }


# ---------------------------------------------------------------------------
# Visual Component Factories
# ---------------------------------------------------------------------------
def make_header(vid: str, title: str, subtitle: str) -> dict:
    body = {
        "visualType": "textbox",
        "objects": {
            "general": [
                {
                    "properties": {
                        "paragraphs": [
                            {
                                "textRuns": [
                                    {
                                        "value": title,
                                        "textStyle": {
                                            "fontFamily": "Segoe UI Semibold",
                                            "fontSize": "18pt",
                                            "fontWeight": "bold",
                                            "color": "#FFFFFF",
                                        },
                                    }
                                ],
                                "horizontalTextAlignment": "left",
                            },
                            {
                                "textRuns": [
                                    {
                                        "value": subtitle,
                                        "textStyle": {
                                            "fontFamily": "Segoe UI",
                                            "fontSize": "9pt",
                                            "color": "#CBD5E1",
                                        },
                                    }
                                ],
                                "horizontalTextAlignment": "left",
                            },
                        ]
                    }
                }
            ]
        },
        "visualContainerObjects": {
            "background": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": solid_color("#0F172A"),
                        "transparency": lit("0D"),
                    }
                }
            ],
            "border": [{"properties": {"show": lit("false")}}],
            "title": [{"properties": {"show": lit("false")}}],
            "padding": [
                {
                    "properties": {
                        "top": lit("6D"),
                        "bottom": lit("4D"),
                        "left": lit("14D"),
                        "right": lit("14D"),
                    }
                }
            ],
        },
    }
    return make_visual(vid, 0, 0, 1280, 62, 100, 0, body)


def make_page_navigator(vid: str) -> dict:
    body = {
        "visualType": "pageNavigator",
        "objects": {},
        "visualContainerObjects": {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "title": [{"properties": {"show": lit("false")}}],
        },
    }
    return make_visual(vid, 730, 13, 534, 36, 200, 1, body)


def make_slicer(vid: str, x: float, w: float, tab: int, entity: str, prop: str, header_label: str) -> dict:
    body = {
        "visualType": "slicer",
        "query": {
            "queryState": {
                "Values": {"projections": [col_proj(entity, prop, active=True)]}
            }
        },
        "objects": {
            "data": [{"properties": {"mode": lit("'Dropdown'")}}],
            "header": [
                {
                    "properties": {
                        "show": lit("true"),
                        "text": lit(f"'{header_label}'"),
                        "fontColor": solid_color("#334155"),
                        "fontFamily": lit("'Segoe UI Semibold'"),
                        "textSize": lit("9D"),
                    }
                }
            ],
        },
        "visualContainerObjects": card_container_objects("", show_title=False),
        "drillFilterOtherVisuals": True,
    }
    return make_visual(vid, x, 68, w, 52, 300 + tab, tab, body)


def make_card(vid: str, x: float, y: float, w: float, h: float, tab: int, measure_name: str, label: str = None) -> dict:
    body = {
        "visualType": "card",
        "query": {
            "queryState": {
                "Values": {"projections": [meas_proj("_Measures", measure_name)]}
            }
        },
        "objects": {
            "labels": [
                {
                    "properties": {
                        "color": solid_color("#0F172A"),
                        "fontSize": lit("22D"),
                        "fontFamily": lit("'Segoe UI Semibold'"),
                    }
                }
            ],
            "categoryLabels": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": solid_color("#64748B"),
                        "fontSize": lit("9D"),
                    }
                }
            ],
        },
        "visualContainerObjects": card_container_objects(label or "", show_title=bool(label)),
        "drillFilterOtherVisuals": True,
    }
    return make_visual(vid, x, y, w, h, 400 + tab, tab, body)


def make_chart(vid: str, x: float, y: float, w: float, h: float, tab: int, vtype: str, title: str,
               query_state: dict, sort_def: dict = None, objects: dict = None) -> dict:
    query = {"queryState": query_state}
    if sort_def:
        query["sortDefinition"] = sort_def
    body = {
        "visualType": vtype,
        "query": query,
        "objects": objects or {},
        "visualContainerObjects": card_container_objects(title, show_title=True),
        "drillFilterOtherVisuals": True,
    }
    return make_visual(vid, x, y, w, h, 500 + tab, tab, body)


def make_table(vid: str, x: float, y: float, w: float, h: float, tab: int, title: str,
               projections: list, sort_def: dict = None) -> dict:
    return make_chart(
        vid, x, y, w, h, tab, "tableEx", title,
        {"Values": {"projections": projections}},
        sort_def=sort_def,
    )


def make_matrix(vid: str, x: float, y: float, w: float, h: float, tab: int, title: str,
                rows: list, cols: list, vals: list) -> dict:
    return make_chart(
        vid, x, y, w, h, tab, "pivotTable", title,
        {
            "Rows": {"projections": rows},
            "Columns": {"projections": cols},
            "Values": {"projections": vals},
        },
    )


def common_chrome(page_prefix: str, title: str, subtitle: str) -> list:
    return [
        make_header(f"{page_prefix}_hdr", title, subtitle),
        make_page_navigator(f"{page_prefix}_nav"),
        make_slicer(f"{page_prefix}_sl_yr", 16, 220, 10, "DimDate", "Year", "Year"),
        make_slicer(f"{page_prefix}_sl_mk", 248, 320, 11, "DimGeography", "Market", "Market"),
        make_slicer(f"{page_prefix}_sl_ct", 580, 340, 12, "DimProduct", "Category Display Name", "Category"),
        make_slicer(f"{page_prefix}_sl_sm", 932, 332, 13, "DimShipping", "Shipping Mode", "Shipping Mode"),
    ]


# ---------------------------------------------------------------------------
# 5 Report Pages Specification (1280 x 720, zero non-header overlaps)
# ---------------------------------------------------------------------------
def build_all_pages() -> dict:
    pages = {}

    # PAGE 1: EXECUTIVE OVERVIEW
    p1 = common_chrome(
        "p1",
        "Executive Overview",
        "Supply Chain & Logistics Analytics  •  2015–2018  •  Revenue = Net Sales | Delivery = Valid Orders",
    )
    for i, mname in enumerate(["Total Net Sales", "Total Profit", "Profit Margin %", "Total Orders", "Late Delivery Rate %"]):
        p1.append(make_card(f"p1_kpi_{i+1}", 16 + i * 252, 128, 240, 84, 20 + i, mname))
    p1.append(make_chart(
        "p1_combo_trend", 16, 222, 790, 237, 30,
        "lineClusteredColumnComboChart",
        "Monthly Net Sales & Profit Trend",
        {
            "Category": {"projections": [col_proj("DimDate", "Year Month")]},
            "Y": {"projections": [meas_proj("_Measures", "Total Net Sales")]},
            "Y2": {"projections": [meas_proj("_Measures", "Total Profit")]},
        },
        sort_def={"sort": [{"field": {"Column": {"Expression": {"SourceRef": {"Entity": "DimDate"}}, "Property": "Year Month"}}, "direction": "Ascending"}], "isDefaultSort": True},
    ))
    p1.append(make_chart(
        "p1_bar_market", 818, 222, 446, 237, 31,
        "clusteredBarChart",
        "Net Sales by Market",
        {
            "Category": {"projections": [col_proj("DimGeography", "Market")]},
            "Y": {"projections": [meas_proj("_Measures", "Total Net Sales")]},
        },
        sort_def=sort_desc("_Measures", "Total Net Sales"),
    ))
    p1.append(make_chart(
        "p1_bar_cat", 16, 471, 618, 237, 32,
        "clusteredBarChart",
        "Top 10 Categories by Profit",
        {
            "Category": {"projections": [col_proj("DimProduct", "Category Display Name")]},
            "Y": {"projections": [meas_proj("_Measures", "Top 10 Categories Profit")]},
        },
        sort_def=sort_desc("_Measures", "Top 10 Categories Profit"),
    ))
    p1.append(make_table(
        "p1_tbl_market", 646, 471, 618, 237, 33,
        "Market Performance Summary",
        [
            col_proj("DimGeography", "Market"),
            meas_proj("_Measures", "Total Net Sales"),
            meas_proj("_Measures", "Total Profit"),
            meas_proj("_Measures", "Profit Margin %"),
            meas_proj("_Measures", "Valid Orders"),
            meas_proj("_Measures", "Late Delivery Rate %"),
        ],
        sort_def=sort_desc("_Measures", "Total Net Sales"),
    ))
    pages["exec_overview"] = p1

    # PAGE 2: SHIPPING & LOGISTICS
    p2 = common_chrome(
        "p2",
        "Shipping & Logistics Performance",
        "Order-Level Grain (Valid Orders = 62,897)  •  No freight cost column in source dataset",
    )
    for i, mname in enumerate([
        "Late Delivery Rate %",
        "On-Time Delivery Rate %",
        "Avg Actual Shipping Days",
        "Avg Shipping Delay Days",
        "Simulated Late Rate % (SLA Realigned)",
    ]):
        p2.append(make_card(f"p2_kpi_{i+1}", 16 + i * 252, 128, 240, 84, 20 + i, mname))
    p2.append(make_chart(
        "p2_col_mode_late", 16, 222, 618, 237, 30,
        "clusteredColumnChart",
        "Late Delivery Rate % by Shipping Mode",
        {
            "Category": {"projections": [col_proj("DimShipping", "Shipping Mode")]},
            "Y": {"projections": [meas_proj("_Measures", "Late Delivery Rate %")]},
        },
        sort_def=sort_desc("_Measures", "Late Delivery Rate %"),
    ))
    p2.append(make_chart(
        "p2_col_sla_vs_act", 646, 222, 618, 237, 31,
        "clusteredColumnChart",
        "Scheduled SLA vs. Actual Shipping Days",
        {
            "Category": {"projections": [col_proj("DimShipping", "Shipping Mode")]},
            "Y": {
                "projections": [
                    meas_proj("_Measures", "Avg Scheduled Shipping Days"),
                    meas_proj("_Measures", "Avg Actual Shipping Days"),
                ]
            },
        },
    ))
    p2.append(make_chart(
        "p2_line_late_trend", 16, 471, 618, 237, 32,
        "lineChart",
        "Monthly Late Delivery Rate % Trend",
        {
            "Category": {"projections": [col_proj("DimDate", "Year Month")]},
            "Y": {"projections": [meas_proj("_Measures", "Late Delivery Rate %")]},
        },
        sort_def={"sort": [{"field": {"Column": {"Expression": {"SourceRef": {"Entity": "DimDate"}}, "Property": "Year Month"}}, "direction": "Ascending"}], "isDefaultSort": True},
    ))
    p2.append(make_matrix(
        "p2_mtx_reg_mode", 646, 471, 618, 237, 33,
        "Late Delivery Rate % — Region × Shipping Mode",
        rows=[col_proj("DimGeography", "Order Region")],
        cols=[col_proj("DimShipping", "Shipping Mode")],
        vals=[meas_proj("_Measures", "Late Delivery Rate %")],
    ))
    pages["shipping_logistics"] = p2

    # PAGE 3: PRODUCT & PROFITABILITY
    p3 = common_chrome(
        "p3",
        "Product & Profitability Analysis",
        "118 SKUs  •  51 Unique Categories  •  Source catalog contains mislabeled category tags",
    )
    for i, mname in enumerate(["Total Products", "Loss-Making Products", "Loss-Making Items", "Discount Rate %"]):
        p3.append(make_card(f"p3_kpi_{i+1}", 16 + i * 315, 128, 303, 84, 20 + i, mname))
    p3.append(make_chart(
        "p3_bar_top_rev", 16, 222, 618, 237, 30,
        "clusteredBarChart",
        "Top 10 Products by Net Sales",
        {
            "Category": {"projections": [col_proj("DimProduct", "Product Name")]},
            "Y": {"projections": [meas_proj("_Measures", "Top 10 Products Net Sales")]},
        },
        sort_def=sort_desc("_Measures", "Top 10 Products Net Sales"),
    ))
    p3.append(make_chart(
        "p3_bar_top_prof", 646, 222, 618, 237, 31,
        "clusteredBarChart",
        "Top 10 Products by Profit",
        {
            "Category": {"projections": [col_proj("DimProduct", "Product Name")]},
            "Y": {"projections": [meas_proj("_Measures", "Top 10 Products Profit")]},
        },
        sort_def=sort_desc("_Measures", "Top 10 Products Profit"),
    ))
    p3.append(make_chart(
        "p3_scatter_prod", 16, 471, 618, 237, 32,
        "scatterChart",
        "Product Revenue vs. Profit Margin %",
        {
            "Category": {"projections": [col_proj("DimProduct", "Product Name")]},
            "X": {"projections": [meas_proj("_Measures", "Total Net Sales")]},
            "Y": {"projections": [meas_proj("_Measures", "Profit Margin %")]},
            "Size": {"projections": [meas_proj("_Measures", "Total Orders")]},
        },
    ))
    p3.append(make_table(
        "p3_tbl_loss", 646, 471, 618, 237, 33,
        "Loss-Making Products (Net Profit < $0)",
        [
            col_proj("DimProduct", "Product Name"),
            col_proj("DimProduct", "Category Display Name"),
            meas_proj("_Measures", "Loss-Making Product Sales"),
            meas_proj("_Measures", "Loss-Making Product Profit"),
            meas_proj("_Measures", "Loss-Making Product Margin %"),
        ],
        sort_def={"sort": [{"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": "Loss-Making Product Profit"}}, "direction": "Ascending"}], "isDefaultSort": True},
    ))
    pages["product_profitability"] = p3

    # PAGE 4: CUSTOMER ANALYTICS
    p4 = common_chrome(
        "p4",
        "Customer Analytics",
        "20,652 Unique Customers  •  B2C/SMB Base  •  Billing States: US & Puerto Rico",
    )
    for i, mname in enumerate(["Total Customers", "Revenue per Customer", "Average Order Value", "Repeat Customer Rate %"]):
        p4.append(make_card(f"p4_kpi_{i+1}", 16 + i * 315, 128, 303, 84, 20 + i, mname))
    p4.append(make_chart(
        "p4_col_segment", 16, 222, 618, 237, 30,
        "clusteredColumnChart",
        "Net Sales & Profit by Customer Segment",
        {
            "Category": {"projections": [col_proj("DimCustomer", "Customer Segment")]},
            "Y": {
                "projections": [
                    meas_proj("_Measures", "Total Net Sales"),
                    meas_proj("_Measures", "Total Profit"),
                ]
            },
        },
        sort_def=sort_desc("_Measures", "Total Net Sales"),
    ))
    p4.append(make_chart(
        "p4_bar_states", 646, 222, 618, 237, 31,
        "clusteredBarChart",
        "Top 10 Customer States / Territories",
        {
            "Category": {"projections": [col_proj("DimCustomer", "Customer State")]},
            "Y": {"projections": [meas_proj("_Measures", "Top 10 States Customers")]},
        },
        sort_def=sort_desc("_Measures", "Top 10 States Customers"),
    ))
    p4.append(make_table(
        "p4_tbl_top10", 16, 471, 618, 237, 32,
        "Top 10 Customers by Net Sales",
        [
            col_proj("DimCustomer", "Customer Full Name"),
            col_proj("DimCustomer", "Customer Segment"),
            meas_proj("_Measures", "Top 10 Customers Orders"),
            meas_proj("_Measures", "Top 10 Customers Net Sales"),
            meas_proj("_Measures", "Top 10 Customers Profit"),
            meas_proj("_Measures", "Top 10 Customers Margin %"),
        ],
        sort_def=sort_desc("_Measures", "Top 10 Customers Net Sales"),
    ))
    p4.append(make_table(
        "p4_tbl_seg", 646, 471, 618, 237, 33,
        "Customer Segment Purchasing Behavior",
        [
            col_proj("DimCustomer", "Customer Segment"),
            meas_proj("_Measures", "Total Customers"),
            meas_proj("_Measures", "Total Orders"),
            meas_proj("_Measures", "Average Order Value"),
            meas_proj("_Measures", "Avg Orders per Customer"),
            meas_proj("_Measures", "Profit Margin %"),
        ],
        sort_def=sort_desc("_Measures", "Total Customers"),
    ))
    pages["customer_analytics"] = p4

    # PAGE 5: REGIONAL PERFORMANCE
    p5 = common_chrome(
        "p5",
        "Regional Performance",
        "5 Markets  •  23 Regions  •  164 English Countries  •  Sequential Market-Wave Caveat",
    )
    for i, mname in enumerate(["Total Net Sales", "Total Profit", "Profit Margin %", "Late Delivery Rate %"]):
        p5.append(make_card(f"p5_kpi_{i+1}", 16 + i * 315, 128, 303, 84, 20 + i, mname))
    p5.append(make_chart(
        "p5_bar_top_reg", 16, 222, 618, 237, 30,
        "clusteredBarChart",
        "Top 10 Order Regions by Net Sales",
        {
            "Category": {"projections": [col_proj("DimGeography", "Order Region")]},
            "Y": {"projections": [meas_proj("_Measures", "Top 10 Regions Net Sales")]},
        },
        sort_def=sort_desc("_Measures", "Top 10 Regions Net Sales"),
    ))
    p5.append(make_chart(
        "p5_map_country", 646, 222, 618, 237, 31,
        "map",
        "Global Net Sales by Country",
        {
            "Category": {"projections": [col_proj("DimGeography", "Order Country")]},
            "Size": {"projections": [meas_proj("_Measures", "Total Net Sales")]},
        },
    ))
    p5.append(make_matrix(
        "p5_mtx_wave", 16, 471, 618, 237, 32,
        "Order Items by Market × Quarter (Wave Audit)",
        rows=[col_proj("DimGeography", "Market")],
        cols=[col_proj("DimDate", "Year Quarter")],
        vals=[meas_proj("_Measures", "Total Order Items")],
    ))
    p5.append(make_table(
        "p5_tbl_reg", 646, 471, 618, 237, 33,
        "Regional Performance Scorecard",
        [
            col_proj("DimGeography", "Order Region"),
            col_proj("DimGeography", "Market"),
            meas_proj("_Measures", "Total Net Sales"),
            meas_proj("_Measures", "Total Profit"),
            meas_proj("_Measures", "Profit Margin %"),
            meas_proj("_Measures", "Late Delivery Rate %"),
            meas_proj("_Measures", "Avg Shipping Delay Days"),
        ],
        sort_def=sort_desc("_Measures", "Total Net Sales"),
    ))
    pages["regional_performance"] = p5

    return pages


# ---------------------------------------------------------------------------
# Strict TMDL Field Parser & Verifier
# ---------------------------------------------------------------------------
def parse_tmdl_schema() -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    cols = {}
    meas = {}
    for p in TABLES_DIR.glob("*.tmdl"):
        text = p.read_text(encoding="utf-8")
        table_name = p.stem
        cols[table_name] = set()
        meas[table_name] = set()
        for line in text.splitlines():
            m_col = re.match(r"^\tcolumn\s+(?:'([^']+)'|(\S+))", line)
            if m_col:
                cols[table_name].add(m_col.group(1) or m_col.group(2))
            m_meas = re.match(r"^\tmeasure\s+(?:'([^']+)'|(\S+))\s*=", line)
            if m_meas:
                meas[table_name].add(m_meas.group(1) or m_meas.group(2))
    return cols, meas


def iter_field_refs(obj):
    if isinstance(obj, dict):
        if "Column" in obj and isinstance(obj["Column"], dict):
            ent = obj["Column"].get("Expression", {}).get("SourceRef", {}).get("Entity")
            prop = obj["Column"].get("Property")
            if ent and prop:
                yield ("Column", ent, prop)
        if "Measure" in obj and isinstance(obj["Measure"], dict):
            ent = obj["Measure"].get("Expression", {}).get("SourceRef", {}).get("Entity")
            prop = obj["Measure"].get("Property")
            if ent and prop:
                yield ("Measure", ent, prop)
        for v in obj.values():
            yield from iter_field_refs(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from iter_field_refs(item)


def rects_overlap(a: dict, b: dict) -> bool:
    ax1, ay1 = a["x"], a["y"]
    ax2, ay2 = ax1 + a["width"], ay1 + a["height"]
    bx1, by1 = b["x"], b["y"]
    bx2, by2 = bx1 + b["width"], by1 + b["height"]
    return not (ax2 <= bx1 or bx2 <= ax1 or ay2 <= by1 or by2 <= ay1)


def main() -> None:
    pages = build_all_pages()
    tmdl_cols, tmdl_meas = parse_tmdl_schema()

    total_written = 0
    errors = []

    for page_id, visuals in pages.items():
        vroot = PAGES_DIR / page_id / "visuals"
        if vroot.exists():
            shutil.rmtree(vroot)
        vroot.mkdir(parents=True, exist_ok=True)

        # Write files
        for v in visuals:
            vdir = vroot / v["name"]
            vdir.mkdir(parents=True, exist_ok=True)
            vfile = vdir / "visual.json"
            vfile.write_text(json.dumps(v, indent=2), encoding="utf-8")
            total_written += 1

        # Re-read & verify strictly
        content_visuals = []
        for vfile in sorted(vroot.glob("*/visual.json")):
            data = json.loads(vfile.read_text(encoding="utf-8"))
            if data.get("$schema") != SCHEMA_URL:
                errors.append(f"{vfile}: unexpected $schema {data.get('$schema')}")
            pos = data["position"]
            if pos["x"] < 0 or pos["y"] < 0 or pos["x"] + pos["width"] > 1280 or pos["y"] + pos["height"] > 720:
                errors.append(f"{page_id}/{data['name']}: out of bounds {pos}")

            # Verify every Column/Measure ref exists verbatim in TMDL
            for kind, ent, prop in iter_field_refs(data.get("visual", {})):
                if kind == "Column":
                    if ent not in tmdl_cols or prop not in tmdl_cols[ent]:
                        errors.append(f"{page_id}/{data['name']}: missing Column {ent}[{prop}]")
                else:
                    if ent not in tmdl_meas or prop not in tmdl_meas[ent]:
                        errors.append(f"{page_id}/{data['name']}: missing Measure {ent}[{prop}]")

            if data["visual"]["visualType"] not in ("textbox", "pageNavigator"):
                content_visuals.append((data["name"], pos))

        # Check pairwise overlaps among all slicers, KPI cards, and charts
        for i in range(len(content_visuals)):
            for j in range(i + 1, len(content_visuals)):
                na, pa = content_visuals[i]
                nb, pb = content_visuals[j]
                if rects_overlap(pa, pb):
                    errors.append(f"{page_id}: overlap between {na} and {nb}")

        print(f"  [OK] {page_id:24s}: {len(visuals):2d} visuals written & validated")

    if errors:
        print("\nVALIDATION FAILED:")
        for e in errors:
            print("  [FAIL]", e)
        sys.exit(1)

    print(f"\nALL {total_written} PBIR VISUALS PASSED SCHEMA, TMDL BINDING, BOUNDS & OVERLAP CHECKS!")


if __name__ == "__main__":
    main()
