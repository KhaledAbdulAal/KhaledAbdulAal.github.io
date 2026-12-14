"""
Step 6: End-to-End Automated QA Verification Suite
Validates data reconciliation, Star Schema referential integrity, JSON/TMDL/.pbit schemas,
1920x1080 PNG visuals, PowerPoint deck, and markdown relative links.
"""

import json
import re
import urllib.parse
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
from PIL import Image
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def check_raw_vs_cleaned():
    # 1. Raw Excel
    with zipfile.ZipFile(ROOT / "Coffee Shop Sales.xlsx") as z:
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
    raw = pd.DataFrame(rows[1:], columns=rows[0])
    raw_tx = len(raw)
    raw_qty = int(raw["transaction_qty"].astype(int).sum())
    raw_rev = round(float((raw["transaction_qty"].astype(int) * raw["unit_price"].astype(float)).sum()), 2)

    # 2. Cleaned CSVs
    clean_dir = ROOT / "data" / "cleaned"
    fact = pd.read_csv(clean_dir / "FactSales.csv")
    dim_date = pd.read_csv(clean_dir / "DimDate.csv")
    dim_time = pd.read_csv(clean_dir / "DimTime.csv")
    dim_prod = pd.read_csv(clean_dir / "DimProduct.csv")
    dim_store = pd.read_csv(clean_dir / "DimStore.csv")

    csv_tx = len(fact)
    csv_qty = int(fact["TransactionQty"].sum())
    csv_rev = round(float(fact["Revenue"].sum()), 2)

    # 3. Cleaned Excel FactSales sheet
    with zipfile.ZipFile(clean_dir / "Coffee_Shop_Sales_Cleaned.xlsx") as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        sheets = [s.attrib["name"] for s in wb.findall(".//m:sheet", {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"})]
        assert sheets == ["DataDictionary", "DimStore", "DimProduct", "DimDate", "DimTime", "FactSales"], f"Unexpected sheets: {sheets}"
        # Sheet6 is FactSales
        sst_c = []
        if "xl/sharedStrings.xml" in z.namelist():
            with z.open("xl/sharedStrings.xml") as f:
                for _, el in ET.iterparse(f, events=("end",)):
                    if el.tag == NS + "si":
                        sst_c.append("".join(t.text or "" for t in el.iter(NS + "t")))
                        el.clear()
        fact_rows_xl = 0
        xl_qty = 0
        xl_rev = 0.0
        with z.open("xl/worksheets/sheet6.xml") as f:
            header_c = None
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag == NS + "row":
                    vals = []
                    for c in el:
                        t = c.attrib.get("t")
                        if t == "inlineStr":
                            is_el = c.find(NS + "is")
                            val = "".join(x.text or "" for x in is_el.iter(NS + "t")) if is_el is not None else None
                        else:
                            v = c.find(NS + "v")
                            val = v.text if v is not None else None
                            if t == "s" and val is not None:
                                val = sst_c[int(val)]
                        vals.append(val)
                    if header_c is None:
                        header_c = vals
                        idx_qty = header_c.index("TransactionQty")
                        idx_rev = header_c.index("Revenue")
                    else:
                        fact_rows_xl += 1
                        xl_qty += int(float(vals[idx_qty]))
                        xl_rev += float(vals[idx_rev])
                    el.clear()
        xl_rev = round(xl_rev, 2)

    # 4. validation_report.json
    val_rep = json.loads((ROOT / "data" / "validation_report.json").read_text(encoding="utf-8"))
    ck = val_rep["core_kpis"]

    assert raw_tx == csv_tx == fact_rows_xl == ck["total_transactions"] == 149116
    assert raw_qty == csv_qty == xl_qty == ck["total_quantity_sold"] == 214470
    assert raw_rev == csv_rev == xl_rev == ck["total_revenue"] == 698812.33
    print("[PASS] 1. Full reconciliation across Raw Excel, Cleaned CSV, Cleaned Excel & JSON: $698,812.33 | 149,116 tx | 214,470 qty")

    # 5. Referential integrity
    assert fact["TransactionID"].is_unique
    assert dim_date["Date"].is_unique and len(dim_date) == 181
    assert dim_time["TimeKey"].is_unique and len(dim_time) == 1440
    assert dim_prod["ProductID"].is_unique and len(dim_prod) == 80
    assert dim_store["StoreID"].is_unique and len(dim_store) == 3

    assert set(fact["TransactionDate"]).issubset(set(dim_date["Date"]))
    assert set(fact["TimeKey"]).issubset(set(dim_time["TimeKey"]))
    assert set(fact["ProductID"]).issubset(set(dim_prod["ProductID"]))
    assert set(fact["StoreID"]).issubset(set(dim_store["StoreID"]))
    print("[PASS] 2. Star Schema PK uniqueness & 100% FK referential integrity (0 orphan keys)")


def check_powerbi_artifacts():
    pbi = ROOT / "powerbi"
    json_files = [
        pbi / "theme" / "CoffeeShopTheme.json",
        pbi / "Maven_Roasters_Coffee_Shop_Sales.pbip",
        pbi / "Maven_Roasters_Coffee_Shop_Sales.SemanticModel" / "definition.pbism",
        pbi / "Maven_Roasters_Coffee_Shop_Sales.Report" / "definition.pbir",
        pbi / "Maven_Roasters_Coffee_Shop_Sales.Report" / "report.json",
        pbi / "Maven_Roasters_Coffee_Shop_Sales.Report" / "StaticResources" / "RegisteredResources" / "CoffeeShopTheme.json",
        ROOT / "data" / "validation_report.json",
    ]
    for jf in json_files:
        assert jf.exists(), f"Missing JSON: {jf}"
        json.loads(jf.read_text(encoding="utf-8"))
    print(f"[PASS] 3. Parsed all {len(json_files)} Power BI & validation JSON files cleanly")

    pbit = pbi / "Maven_Roasters_Coffee_Shop_Sales.pbit"
    assert pbit.exists()
    required_entries = {
        "[Content_Types].xml",
        "Version",
        "DataModelSchema",
        "Report/Layout",
        "Report/StaticResources/RegisteredResources/CoffeeShopTheme.json",
        "Metadata",
        "Settings",
        "DiagramLayout",
        "SecurityBindings",
    }
    with zipfile.ZipFile(pbit, "r") as z:
        names = set(z.namelist())
        assert required_entries.issubset(names), f"Missing pbit entries: {required_entries - names}"
        ver = z.read("Version").decode("utf-16-le")
        assert ver == "1.28", f"Unexpected version {ver}"
        dms = json.loads(z.read("DataModelSchema").decode("utf-16-le"))
        layout = json.loads(z.read("Report/Layout").decode("utf-16-le"))

    # Cross-check every column/measure referenced in Report/Layout against DataModelSchema
    table_cols = {}
    table_meas = {}
    for t in dms["model"]["tables"]:
        table_cols[t["name"]] = {c["name"] for c in t.get("columns", [])}
        table_meas[t["name"]] = {m["name"] for m in t.get("measures", [])}

    ref_count = 0
    for sec in layout["sections"]:
        for vc in sec["visualContainers"]:
            cfg = json.loads(vc["config"])
            sv = cfg.get("singleVisual", {})
            pq = sv.get("prototypeQuery", {})
            alias_to_ent = {f["Name"]: f["Entity"] for f in pq.get("From", [])}
            for sel in pq.get("Select", []):
                if "Column" in sel:
                    src = sel["Column"]["Expression"]["SourceRef"]["Source"]
                    ent = alias_to_ent[src]
                    prop = sel["Column"]["Property"]
                    assert prop in table_cols[ent], f"Missing column {ent}[{prop}]"
                    ref_count += 1
                elif "Measure" in sel:
                    src = sel["Measure"]["Expression"]["SourceRef"]["Source"]
                    ent = alias_to_ent[src]
                    prop = sel["Measure"]["Property"]
                    assert prop in table_meas[ent], f"Missing measure {ent}[{prop}]"
                    ref_count += 1
    assert len(layout["sections"]) == 6
    print(f"[PASS] 4. Validated .pbit ZIP, DataModelSchema & Report/Layout ({len(layout['sections'])} pages, {ref_count} visual bindings verified)")


def check_screenshots_and_pptx():
    shots = [
        "page1_executive_overview.png",
        "page2_sales_time_analysis.png",
        "page3_product_performance.png",
        "page4_store_performance.png",
        "data_model_star_schema.png",
    ]
    for s in shots:
        p = ROOT / "screenshots" / s
        assert p.exists(), f"Missing screenshot: {p}"
        with Image.open(p) as im:
            assert im.size == (1920, 1080), f"Unexpected size {im.size} for {s}"
    print("[PASS] 5. Verified all 5 PNG screenshots exist at 1920x1080 resolution")

    pptx_path = ROOT / "presentation" / "Maven_Roasters_BI_Presentation.pptx"
    assert pptx_path.exists()
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) == 12, f"Expected 12 slides, got {len(prs.slides)}"
    pic_count = sum(1 for sl in prs.slides for sh in sl.shapes if sh.shape_type == 13)
    assert pic_count == 5, f"Expected 5 embedded images in PPTX, got {pic_count}"
    print(f"[PASS] 6. Verified PowerPoint presentation ({len(prs.slides)} slides, {pic_count} embedded visuals)")


def check_markdown_links():
    md_files = [
        ROOT / "README.md",
        ROOT / "docs" / "Data_Cleaning_and_Preparation.md",
        ROOT / "docs" / "Data_Model_Documentation.md",
        ROOT / "docs" / "DAX_Measures_Documentation.md",
        ROOT / "docs" / "Business_Insights_and_Recommendations.md",
        ROOT / "docs" / "QA_Validation_Report.md",
    ]
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    checked = 0
    for mf in md_files:
        assert mf.exists(), f"Missing doc: {mf}"
        txt = mf.read_text(encoding="utf-8")
        for target in link_re.findall(txt):
            if target.startswith(("http://", "https://", "#")):
                continue
            clean_target = urllib.parse.unquote(target.split("#")[0])
            resolved = (mf.parent / clean_target).resolve()
            assert resolved.exists(), f"Broken link in {mf.name}: {target} -> {resolved}"
            checked += 1
    print(f"[PASS] 7. Verified all {len(md_files)} markdown docs & {checked} relative file/image links")


def main():
    check_raw_vs_cleaned()
    check_powerbi_artifacts()
    check_screenshots_and_pptx()
    check_markdown_links()
    print("\nALL QA CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
