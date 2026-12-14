"""
Step 3: Generate 5 High-Resolution (1920x1080) Power BI-Style Dashboard Screenshots
and Star Schema Diagram directly from verified data/validation_report.json.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import matplotlib.colors as mcolors
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REPORT_JSON = ROOT / "data" / "validation_report.json"
OUT_DIR = ROOT / "screenshots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

with open(REPORT_JSON, "r", encoding="utf-8") as f:
    DATA = json.load(f)

# Exact Coffee Shop Color Palette
DARK_COFFEE = "#3B2F2F"
ESPRESSO = "#5C4033"
CREAM = "#F5F0E8"
CARAMEL = "#C68E4F"
LIGHT_BEIGE = "#E8DCC8"
WHITE = "#FFFFFF"
MUTED_TEXT = "#6E5A4F"
WALNUT = "#8B5A2B"
TAN = "#D2B48C"
GREEN = "#2E7D32"
RED = "#B71C1C"

plt.rcParams["font.family"] = "Segoe UI"
plt.rcParams["axes.edgecolor"] = LIGHT_BEIGE
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["text.parse_math"] = False


def new_canvas(active_tab: int, subtitle: str):
    """Create 1920x1080 (16x9 inches at 120 dpi) canvas with Power BI header, nav bar, and slicer strip."""
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=CREAM)

    # Full background overlay axes for drawing chrome
    bg = fig.add_axes([0, 0, 1, 1], zorder=0)
    bg.set_xlim(0, 1)
    bg.set_ylim(0, 1)
    bg.axis("off")

    # Top Header Bar
    bg.add_patch(patches.Rectangle((0, 0.925), 1, 0.075, facecolor=DARK_COFFEE, edgecolor="none"))
    bg.text(0.018, 0.963, "MAVEN ROASTERS", color=CARAMEL, fontsize=15, fontweight="bold", va="center")
    bg.text(0.165, 0.963, f"|  {subtitle}", color=WHITE, fontsize=13.5, fontweight="semibold", va="center")

    # Navigation Tabs
    tabs = ["Executive Overview", "Sales & Time Analysis", "Product Performance", "Store Performance"]
    tab_w = 0.125
    start_x = 0.405
    for i, label in enumerate(tabs):
        tx = start_x + i * (tab_w + 0.006)
        fill = CARAMEL if i == active_tab else ESPRESSO
        rect = FancyBboxPatch(
            (tx, 0.938), tab_w, 0.048,
            boxstyle="round,pad=0.002,rounding_size=0.006",
            facecolor=fill, edgecolor="none"
        )
        bg.add_patch(rect)
        bg.text(tx + tab_w / 2, 0.962, label, color=WHITE, fontsize=9.2, fontweight="bold" if i == active_tab else "normal", ha="center", va="center")

    # Reset Filters button
    reset_rect = FancyBboxPatch(
        (0.925, 0.938), 0.062, 0.048,
        boxstyle="round,pad=0.002,rounding_size=0.006",
        facecolor=DARK_COFFEE, edgecolor=CARAMEL, linewidth=1.2
    )
    bg.add_patch(reset_rect)
    bg.text(0.956, 0.962, "Reset Filters", color=CREAM, fontsize=8.5, fontweight="semibold", ha="center", va="center")

    # Slicer Strip (y = 0.858 to 0.914)
    slicers = [
        ("DATE RANGE", "2023-01-01  –  2023-06-30"),
        ("STORE LOCATION", "All (3 NYC Locations)"),
        ("PRODUCT CATEGORY", "All (9 Categories)"),
        ("MONTH", "Jan – Jun 2023 (6 Months)"),
    ]
    sw = 0.233
    for i, (slbl, sval) in enumerate(slicers):
        sx = 0.015 + i * (sw + 0.012)
        srect = FancyBboxPatch(
            (sx, 0.858), sw, 0.054,
            boxstyle="round,pad=0.002,rounding_size=0.006",
            facecolor=WHITE, edgecolor=LIGHT_BEIGE, linewidth=1.0
        )
        bg.add_patch(srect)
        bg.text(sx + 0.009, 0.896, slbl, color=MUTED_TEXT, fontsize=7.5, fontweight="bold", va="center")
        bg.text(sx + 0.009, 0.873, sval, color=DARK_COFFEE, fontsize=9.5, fontweight="semibold", va="center")
        # Draw clean dropdown chevron
        cx, cy = sx + sw - 0.015, 0.874
        bg.plot([cx - 0.004, cx, cx + 0.004], [cy + 0.003, cy - 0.003, cy + 0.003], color=ESPRESSO, linewidth=1.4)

    # Subtle Footer
    bg.text(
        0.015, 0.011,
        "Source: Maven Analytics Coffee Shop Sales (Jan–Jun 2023, n = 149,116 transactions)  |  Note: Dataset excludes COGS/cost data; metrics reflect top-line revenue.",
        color=MUTED_TEXT, fontsize=7.8, va="center"
    )
    return fig, bg


def add_card_box(bg, x: float, y: float, w: float, h: float, title: str = "", subtitle: str = ""):
    """Draw a rounded white visual container with subtle shadow and title."""
    shadow = FancyBboxPatch(
        (x + 0.002, y - 0.003), w, h,
        boxstyle="round,pad=0.002,rounding_size=0.008",
        facecolor="#DFD3C3", edgecolor="none", zorder=1
    )
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.002,rounding_size=0.008",
        facecolor=WHITE, edgecolor=LIGHT_BEIGE, linewidth=1.0, zorder=2
    )
    bg.add_patch(shadow)
    bg.add_patch(box)
    if title:
        bg.text(x + 0.012, y + h - 0.022, title, color=DARK_COFFEE, fontsize=11, fontweight="bold", va="center", zorder=3)
    if subtitle:
        bg.text(x + 0.012, y + h - 0.043, subtitle, color=MUTED_TEXT, fontsize=8.3, va="center", zorder=3)


def style_ax(ax):
    ax.set_facecolor(WHITE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(LIGHT_BEIGE)
    ax.spines["bottom"].set_color(LIGHT_BEIGE)
    ax.tick_params(colors=ESPRESSO, labelsize=8.5)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE, alpha=0.8)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------------------
# PAGE 1: Executive Overview
# ---------------------------------------------------------------------------
def render_page1():
    fig, bg = new_canvas(0, "Executive Overview")
    kpis = DATA["core_kpis"]
    monthly = DATA["monthly"]
    jun_mom = monthly[-1]["MoMRevenueGrowthPct"]
    six_m = DATA["six_month_revenue_growth_pct"]

    # 5 KPI Cards (y = 0.728 to 0.842)
    kpi_cards = [
        ("TOTAL REVENUE", f"${kpis['total_revenue']:,.2f}", f"Avg Daily: ${kpis['average_daily_revenue']:,.2f}", DARK_COFFEE),
        ("TOTAL TRANSACTIONS", f"{kpis['total_transactions']:,}", f"Avg Daily: {kpis['average_daily_transactions']:,.1f} tx", ESPRESSO),
        ("TOTAL QUANTITY SOLD", f"{kpis['total_quantity_sold']:,}", f"Avg Items/Tx: {kpis['average_items_per_transaction']:.2f}", WALNUT),
        ("AVG TRANSACTION VALUE", f"${kpis['average_transaction_value']:.2f}", f"Avg Unit Price: ${kpis['average_selling_price']:.2f}", CARAMEL),
        ("REVENUE GROWTH", f"+{jun_mom:.1f}% MoM", f"Jan -> Jun: +{six_m:.1f}% (+$84.8K)", GREEN),
    ]
    kw = 0.184
    for i, (lbl, val, sub, accent) in enumerate(kpi_cards):
        kx = 0.015 + i * (kw + 0.0125)
        add_card_box(bg, kx, 0.728, kw, 0.114)
        # Left accent bar
        bg.add_patch(patches.Rectangle((kx + 0.001, 0.733), 0.0045, 0.104, facecolor=accent, edgecolor="none", zorder=4))
        bg.text(kx + 0.014, 0.820, lbl, color=MUTED_TEXT, fontsize=8.3, fontweight="bold", va="center", zorder=4)
        bg.text(kx + 0.014, 0.781, val, color=DARK_COFFEE if i != 4 else GREEN, fontsize=19, fontweight="bold", va="center", zorder=4)
        bg.text(kx + 0.014, 0.745, sub, color=ESPRESSO, fontsize=8.5, va="center", zorder=4)

    # Row 1: Monthly Revenue Trend (Left) & Revenue by Store (Right)
    add_card_box(bg, 0.015, 0.388, 0.478, 0.324, "Monthly Revenue Trend & MoM Growth %", "Continuous expansion from Mar–Jun (+103.8% Jan to Jun); Feb dip (-6.8%) driven by 28-day month")
    ax1 = fig.add_axes([0.055, 0.422, 0.422, 0.220], zorder=3)
    style_ax(ax1)
    months = [m["MonthShort"] for m in monthly]
    revs = [m["Revenue"] / 1000.0 for m in monthly]
    moms = [m["MoMRevenueGrowthPct"] for m in monthly]
    bars = ax1.bar(months, revs, width=0.52, color=[ESPRESSO, "#9E8C82", ESPRESSO, ESPRESSO, CARAMEL, DARK_COFFEE], zorder=3)
    ax1.set_ylim(0, 200)
    ax1.set_ylabel("Revenue ($K)", fontsize=8.5, color=ESPRESSO)
    for idx, (b, rv, mg) in enumerate(zip(bars, revs, moms)):
        ax1.text(b.get_x() + b.get_width() / 2, rv + 4, f"${rv:,.1f}K", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=DARK_COFFEE)
        if mg is not None:
            col = GREEN if mg >= 0 else RED
            sign = "+" if mg >= 0 else ""
            ax1.text(b.get_x() + b.get_width() / 2, rv / 2, f"{sign}{mg:.1f}%", ha="center", va="center", fontsize=8, fontweight="bold", color=WHITE,
                     bbox=dict(boxstyle="round,pad=0.2", facecolor=col, edgecolor="none", alpha=0.9))

    # Revenue by Store (Horizontal Bar)
    add_card_box(bg, 0.507, 0.388, 0.478, 0.324, "Revenue by Store Location", "Balanced 3-store portfolio: Hell's Kitchen leads ($236.5K, 33.8%); Lower Manhattan leads ATV ($4.81)")
    ax2 = fig.add_axes([0.605, 0.425, 0.355, 0.215], zorder=3)
    style_ax(ax2)
    ax2.grid(axis="x", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE)
    ax2.grid(axis="y", visible=False)
    stores = DATA["stores"][::-1]
    s_names = [s["StoreLocation"] for s in stores]
    s_revs = [s["Revenue"] / 1000.0 for s in stores]
    s_shares = [s["RevenueSharePct"] for s in stores]
    s_atvs = [s["ATV"] for s in stores]
    sb = ax2.barh(s_names, s_revs, height=0.52, color=[TAN, CARAMEL, DARK_COFFEE], zorder=3)
    ax2.set_xlim(0, 305)
    ax2.set_xlabel("Revenue ($K)", fontsize=8.5, color=ESPRESSO)
    for b, rv, sh, atv in zip(sb, s_revs, s_shares, s_atvs):
        ax2.text(rv + 4, b.get_y() + b.get_height() / 2, f"${rv:,.1f}K ({sh:.1f}% | ATV ${atv:.2f})", va="center", ha="left", fontsize=8.5, fontweight="bold", color=DARK_COFFEE)

    # Row 2: Revenue by Category (Left) & Revenue by Day of Week (Right)
    add_card_box(bg, 0.015, 0.036, 0.478, 0.336, "Revenue by Product Category", "Coffee & Tea generate 66.7% of total revenue ($466.4K); Bakery & Hot Chocolate add 22.1%")
    ax3 = fig.add_axes([0.118, 0.072, 0.358, 0.230], zorder=3)
    style_ax(ax3)
    ax3.grid(axis="x", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE)
    ax3.grid(axis="y", visible=False)
    cats = DATA["categories"][::-1]
    c_names = [c["ProductCategory"] for c in cats]
    c_revs = [c["Revenue"] / 1000.0 for c in cats]
    c_pcts = [c["RevenueSharePct"] for c in cats]
    c_cols = [TAN if r < 20 else (CARAMEL if r < 100 else DARK_COFFEE) for r in c_revs]
    cb = ax3.barh(c_names, c_revs, height=0.62, color=c_cols, zorder=3)
    ax3.set_xlim(0, 335)
    ax3.set_xlabel("Revenue ($K)", fontsize=8.5, color=ESPRESSO)
    for b, rv, pct in zip(cb, c_revs, c_pcts):
        ax3.text(rv + 4, b.get_y() + b.get_height() / 2, f"${rv:,.1f}K ({pct:.1f}%)", va="center", ha="left", fontsize=8, fontweight="semibold", color=DARK_COFFEE)

    # Revenue by Day of Week
    add_card_box(bg, 0.507, 0.036, 0.478, 0.336, "Revenue by Day of Week", "Monday ($101.7K) and Friday ($101.4K) lead; daily average is steady (~$3.8K–$3.9K/day) all week")
    ax4 = fig.add_axes([0.550, 0.075, 0.415, 0.225], zorder=3)
    style_ax(ax4)
    dows = DATA["day_of_week"]
    d_names = [d["DayShort"] for d in dows]
    d_revs = [d["Revenue"] / 1000.0 for d in dows]
    d_cols = [DARK_COFFEE if d["DayShort"] in ("Mon", "Fri") else (TAN if d["WeekdayWeekend"] == "Weekend" else ESPRESSO) for d in dows]
    db = ax4.bar(d_names, d_revs, width=0.56, color=d_cols, zorder=3)
    ax4.set_ylim(85, 108)
    ax4.set_ylabel("Revenue ($K)", fontsize=8.5, color=ESPRESSO)
    for b, rv in zip(db, d_revs):
        ax4.text(b.get_x() + b.get_width() / 2, rv + 0.5, f"${rv:,.1f}K", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=DARK_COFFEE)

    fig.savefig(OUT_DIR / "page1_executive_overview.png", dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# PAGE 2: Sales & Time Analysis
# ---------------------------------------------------------------------------
def render_page2():
    fig, bg = new_canvas(1, "Sales & Time Analysis")

    # Top-left: Revenue & Transactions by Hour
    add_card_box(bg, 0.015, 0.455, 0.375, 0.388, "Revenue & Transactions by Hour", "Morning peak 8–10 AM drives $256.5K (36.7% of total revenue)")
    ax1 = fig.add_axes([0.055, 0.500, 0.305, 0.265], zorder=3)
    style_ax(ax1)
    hrs = DATA["hourly"]
    h_lbls = [str(h["Hour"]) for h in hrs]
    h_revs = [h["Revenue"] / 1000.0 for h in hrs]
    h_tx = [h["Transactions"] / 1000.0 for h in hrs]
    h_cols = [CARAMEL if h["Hour"] in (8, 9, 10) else ESPRESSO for h in hrs]
    ax1.bar(h_lbls, h_revs, width=0.65, color=h_cols, zorder=3, label="Rev ($K)")
    ax1.set_ylim(0, 108)
    ax1.set_ylabel("Revenue ($K)", fontsize=8.2, color=ESPRESSO)
    ax1.set_xlabel("Hour of Day (24h)", fontsize=8.2, color=ESPRESSO)
    ax1_r = ax1.twinx()
    ax1_r.set_zorder(4)
    ax1_r.patch.set_visible(False)
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["left"].set_visible(False)
    ax1_r.spines["right"].set_color(LIGHT_BEIGE)
    ax1_r.plot(h_lbls, h_tx, color=DARK_COFFEE, marker="o", markersize=3.5, linewidth=1.8, label="Transactions (K)", zorder=5)
    ax1_r.set_ylim(0, 22.5)
    ax1_r.set_ylabel("Transactions (K)", fontsize=8.2, color=DARK_COFFEE)
    ax1_r.tick_params(colors=DARK_COFFEE, labelsize=8)
    ax1.annotate("Peak: 10 AM\n$88.7K | 18.5K tx", xy=(4, 88.7), xytext=(6.2, 84),
                 arrowprops=dict(arrowstyle="->", color=DARK_COFFEE, lw=1.0),
                 fontsize=7.6, fontweight="bold", color=DARK_COFFEE)
    # Compact inline legend (single Rev bar handle + Tx line handle)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend([h1[0], h2[0]], ["Rev ($K)", "Tx (K)"], loc="upper right", frameon=True, facecolor=WHITE, edgecolor=LIGHT_BEIGE, fontsize=7.2, ncol=2)

    # Top-middle: Revenue & Transactions by Day of Week
    add_card_box(bg, 0.402, 0.455, 0.310, 0.388, "Revenue & Transactions by Day", "Mon & Fri peak; Sat lower total due to 25 vs 26 days")
    ax2 = fig.add_axes([0.440, 0.500, 0.232, 0.265], zorder=3)
    style_ax(ax2)
    dows = DATA["day_of_week"]
    d_lbls = [d["DayShort"] for d in dows]
    d_revs = [d["Revenue"] / 1000.0 for d in dows]
    d_tx = [d["Transactions"] / 1000.0 for d in dows]
    ax2.bar(d_lbls, d_revs, width=0.55, color=ESPRESSO, zorder=3, label="Rev ($K)")
    ax2.set_ylim(85, 108)
    ax2.set_ylabel("Revenue ($K)", fontsize=8.2, color=ESPRESSO)
    ax2_r = ax2.twinx()
    ax2_r.set_zorder(4)
    ax2_r.patch.set_visible(False)
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["left"].set_visible(False)
    ax2_r.plot(d_lbls, d_tx, color=CARAMEL, marker="s", markersize=4.5, linewidth=2.0, zorder=5, label="Tx (K)")
    ax2_r.set_ylim(18.5, 23.2)
    ax2_r.set_ylabel("Transactions (K)", fontsize=8.2, color=CARAMEL)
    ax2_r.tick_params(colors=CARAMEL, labelsize=8)
    ax2.plot([], [], color=CARAMEL, marker="s", markersize=4.5, linewidth=2.0, label="Tx (K)")
    ax2.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor=LIGHT_BEIGE, fontsize=7.2, ncol=2)

    # Top-right: Sales by Time Period Donut
    add_card_box(bg, 0.724, 0.455, 0.261, 0.388, "Sales by Time Period", "Morning (6–11 AM) captures 55.6% of sales")
    ax3 = fig.add_axes([0.734, 0.475, 0.241, 0.310], zorder=3)
    tp = DATA["time_period"]
    tp_lbls = [f"{t['TimePeriod']}\n${t['Revenue']/1000:,.1f}K ({t['RevenueSharePct']:.1f}%)" for t in tp]
    tp_vals = [t["Revenue"] for t in tp]
    wedges, texts = ax3.pie(
        tp_vals, labels=tp_lbls, startangle=140,
        colors=[DARK_COFFEE, CARAMEL, TAN],
        wedgeprops=dict(width=0.42, edgecolor=WHITE, linewidth=2),
        textprops=dict(fontsize=8.2, color=DARK_COFFEE, fontweight="semibold"),
        labeldistance=1.14
    )
    ax3.text(0, 0, "$698.8K\nTotal", ha="center", va="center", fontsize=10, fontweight="bold", color=DARK_COFFEE)

    # Bottom-left: Day x Hour Heatmap
    add_card_box(bg, 0.015, 0.036, 0.475, 0.405, "Day × Hour Revenue Heatmap", "Consistent 8–10 AM surge every day; steep drop after 7 PM (20:00)")
    ax4 = fig.add_axes([0.058, 0.080, 0.415, 0.285], zorder=3)
    mat_dict = DATA["day_hour_revenue_matrix"]
    hrs_list = list(range(6, 21))
    days_list = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    mat = np.array([[mat_dict[str(d)][str(h)] for h in hrs_list] for d in range(1, 8)]) / 1000.0
    cmap = mcolors.LinearSegmentedColormap.from_list("coffee_heat", [CREAM, TAN, CARAMEL, ESPRESSO, DARK_COFFEE])
    im = ax4.imshow(mat, aspect="auto", cmap=cmap)
    ax4.set_xticks(range(len(hrs_list)))
    ax4.set_xticklabels([f"{h}" for h in hrs_list], fontsize=8, color=ESPRESSO)
    ax4.set_yticks(range(len(days_list)))
    ax4.set_yticklabels(days_list, fontsize=8.5, fontweight="semibold", color=DARK_COFFEE)
    ax4.set_xlabel("Hour of Day", fontsize=8.2, color=ESPRESSO)
    for r in range(mat.shape[0]):
        for c in range(mat.shape[1]):
            val = mat[r, c]
            tcol = WHITE if val > 7.8 else DARK_COFFEE
            ax4.text(c, r, f"{val:.1f}", ha="center", va="center", fontsize=6.6, color=tcol, fontweight="semibold")

    # Bottom-middle: Monthly Sales Trend (Area)
    add_card_box(bg, 0.502, 0.036, 0.235, 0.405, "Monthly Sales Trend", "Daily run-rate rose from $2.6K to $5.5K/day")
    ax5 = fig.add_axes([0.535, 0.085, 0.188, 0.275], zorder=3)
    style_ax(ax5)
    m_data = DATA["monthly"]
    m_lbls = [m["MonthShort"] for m in m_data]
    m_revs = [m["Revenue"] / 1000.0 for m in m_data]
    ax5.fill_between(m_lbls, m_revs, color=CARAMEL, alpha=0.35, zorder=2)
    ax5.plot(m_lbls, m_revs, color=DARK_COFFEE, marker="o", linewidth=2.2, zorder=3)
    ax5.set_ylim(50, 190)
    ax5.set_ylabel("Revenue ($K)", fontsize=8.2, color=ESPRESSO)
    for i, (x, y) in enumerate(zip(m_lbls, m_revs)):
        ha = "right" if i == 3 else "center"
        dx = -0.10 if i == 3 else 0.0
        ax5.text(i + dx, y + 7.5, f"${y:.0f}K", ha=ha, fontsize=7.8, fontweight="bold", color=DARK_COFFEE)

    # Bottom-right: Weekday vs Weekend Normalized Comparison
    add_card_box(bg, 0.749, 0.036, 0.236, 0.405, "Weekday vs Weekend (Daily Avg)", "Near parity: $3,874/day vs $3,828/day (-1.2%)")
    ax6 = fig.add_axes([0.788, 0.085, 0.182, 0.275], zorder=3)
    style_ax(ax6)
    ww = DATA["weekday_vs_weekend"]
    ww_lbls = [w["WeekdayWeekend"] for w in ww]
    ww_daily = [w["DailyAvgRevenue"] for w in ww]
    ww_txd = [w["DailyAvgTransactions"] for w in ww]
    wb = ax6.bar(ww_lbls, ww_daily, width=0.45, color=[DARK_COFFEE, CARAMEL], zorder=3)
    ax6.set_ylim(0, 4700)
    ax6.set_ylabel("Avg Daily Revenue ($)", fontsize=8.2, color=ESPRESSO)
    for b, dv, tx, w_item in zip(wb, ww_daily, ww_txd, ww):
        ax6.text(b.get_x() + b.get_width() / 2, dv + 110, f"${dv:,.0f}/day\n({tx:.0f} tx/d)", ha="center", va="bottom", fontsize=8, fontweight="bold", color=DARK_COFFEE)
        ax6.text(b.get_x() + b.get_width() / 2, dv / 2, f"Total Share\n{w_item['RevenueSharePct']:.1f}%\n({w_item['Days']} days)", ha="center", va="center", fontsize=7.8, color=WHITE, fontweight="semibold")

    fig.savefig(OUT_DIR / "page2_sales_time_analysis.png", dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# PAGE 3: Product Performance
# ---------------------------------------------------------------------------
def render_page3():
    fig, bg = new_canvas(2, "Product Performance")

    # Top-left: Category Revenue & Contribution %
    add_card_box(bg, 0.015, 0.460, 0.315, 0.383, "Category Revenue & Volume Share", "Coffee (38.6% rev) & Tea (28.1% rev) dominate; Flavours = 4.9% qty / 1.2% rev")
    ax1 = fig.add_axes([0.105, 0.495, 0.212, 0.285], zorder=3)
    style_ax(ax1)
    ax1.grid(axis="x", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE)
    ax1.grid(axis="y", visible=False)
    cats = DATA["categories"][::-1]
    c_lbls = [c["ProductCategory"].replace("Drinking Chocolate", "Drink. Choc.").replace("Packaged Chocolate", "Pack. Choc.") for c in cats]
    c_revs = [c["Revenue"] / 1000.0 for c in cats]
    c_sh = [c["RevenueSharePct"] for c in cats]
    cb = ax1.barh(c_lbls, c_revs, height=0.62, color=[CARAMEL if r < 85 else DARK_COFFEE for r in c_revs], zorder=3)
    ax1.set_xlim(0, 360)
    ax1.set_xlabel("Revenue ($K)", fontsize=8, color=ESPRESSO)
    for b, rv, sh in zip(cb, c_revs, c_sh):
        ax1.text(rv + 4, b.get_y() + b.get_height() / 2, f"${rv:,.1f}K ({sh:.1f}%)", va="center", fontsize=7.5, fontweight="semibold", color=DARK_COFFEE)

    # Top-middle: Top 10 Products by Revenue
    add_card_box(bg, 0.342, 0.460, 0.315, 0.383, "Top 10 Products by Revenue", "Large Hot Chocolates & Barista Espresso lead revenue")
    ax2 = fig.add_axes([0.468, 0.495, 0.176, 0.285], zorder=3)
    style_ax(ax2)
    ax2.grid(axis="x", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE)
    ax2.grid(axis="y", visible=False)
    t10r = DATA["top10_products_revenue"][::-1]
    r_lbls = [p["ProductDetail"].replace("Sustainably Grown Organic", "Sust. Organic").replace("Morning Sunrise", "Morn. Sunrise") for p in t10r]
    r_vals = [p["Revenue"] / 1000.0 for p in t10r]
    rb = ax2.barh(r_lbls, r_vals, height=0.62, color=ESPRESSO, zorder=3)
    ax2.set_xlim(0, 26.5)
    ax2.set_xlabel("Revenue ($K)", fontsize=8, color=ESPRESSO)
    ax2.tick_params(axis="y", labelsize=7.4)
    for b, rv in zip(rb, r_vals):
        ax2.text(rv + 0.4, b.get_y() + b.get_height() / 2, f"${rv:.1f}K", va="center", fontsize=7.4, fontweight="bold", color=DARK_COFFEE)

    # Top-right: Top 10 Products by Quantity
    add_card_box(bg, 0.669, 0.460, 0.316, 0.383, "Top 10 Products by Quantity Sold", "Earl Grey Rg leads volume (4,708 units) at lower ASP ($2.50)")
    ax3 = fig.add_axes([0.796, 0.495, 0.176, 0.285], zorder=3)
    style_ax(ax3)
    ax3.grid(axis="x", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE)
    ax3.grid(axis="y", visible=False)
    t10q = DATA["top10_products_quantity"][::-1]
    q_lbls = [p["ProductDetail"].replace("Columbian Medium Roast", "Columbian Med.").replace("Our Old Time Diner Blend", "Diner Blend").replace("Traditional Blend", "Trad. Blend").replace("Morning Sunrise", "Morn. Sunrise") for p in t10q]
    q_vals = [p["Quantity"] for p in t10q]
    qb = ax3.barh(q_lbls, q_vals, height=0.62, color=CARAMEL, zorder=3)
    ax3.set_xlim(0, 5600)
    ax3.set_xlabel("Units Sold", fontsize=8, color=ESPRESSO)
    ax3.tick_params(axis="y", labelsize=7.4)
    for b, qv in zip(qb, q_vals):
        ax3.text(qv + 80, b.get_y() + b.get_height() / 2, f"{qv:,}", va="center", fontsize=7.4, fontweight="bold", color=DARK_COFFEE)

    # Bottom-left: Bottom 10 Products by Quantity
    add_card_box(bg, 0.015, 0.036, 0.390, 0.410, "Bottom 10 Products by Quantity Sold", "Retail packaged goods (<1 unit/day across all 3 stores)")
    ax4 = fig.add_axes([0.165, 0.072, 0.225, 0.305], zorder=3)
    style_ax(ax4)
    ax4.grid(axis="x", linestyle="--", linewidth=0.5, color=LIGHT_BEIGE)
    ax4.grid(axis="y", visible=False)
    b10 = DATA["bottom10_products_quantity"][::-1]
    b_lbls = [f"{p['ProductDetail']} ({p['ProductCategory'][:4]})" for p in b10]
    b_vals = [p["Quantity"] for p in b10]
    bb = ax4.barh(b_lbls, b_vals, height=0.62, color=TAN, edgecolor=ESPRESSO, linewidth=0.6, zorder=3)
    ax4.set_xlim(0, 190)
    ax4.set_xlabel("Units Sold (6 Months)", fontsize=8, color=ESPRESSO)
    ax4.tick_params(axis="y", labelsize=7.4)
    for b, qv, p in zip(bb, b_vals, b10):
        ax4.text(qv + 3, b.get_y() + b.get_height() / 2, f"{qv} (${p['Revenue']:,.0f})", va="center", fontsize=7.3, fontweight="semibold", color=DARK_COFFEE)

    # Bottom-right: Product Performance Matrix (Styled Table)
    add_card_box(bg, 0.417, 0.036, 0.568, 0.410, "Product Performance Matrix (Category Summary | Drill: Category → Type → Detail)", "Highlights high-volume/low-ASP Flavours ($0.80) vs high-ASP retail Coffee Beans ($21.93)")
    ax5 = fig.add_axes([0.427, 0.052, 0.548, 0.335], zorder=3)
    ax5.axis("off")
    ax5.set_xlim(0, 1)
    ax5.set_ylim(0, 11)

    headers = ["Category", "SKUs", "Revenue", "Rev %", "Qty Sold", "Qty %", "ASP", "Role"]
    col_x = [0.01, 0.23, 0.31, 0.44, 0.54, 0.66, 0.75, 0.85]
    # Header row
    ax5.add_patch(patches.Rectangle((0, 9.9), 1.0, 0.95, facecolor=DARK_COFFEE, edgecolor="none"))
    for cx, htxt in zip(col_x, headers):
        ax5.text(cx, 10.35, htxt, color=WHITE, fontsize=8.3, fontweight="bold", va="center")

    roles = {
        "Coffee": "Core Anchor",
        "Tea": "Core Anchor",
        "Bakery": "Attach / Food",
        "Drinking Chocolate": "High-Ticket Bev",
        "Coffee beans": "Premium Retail",
        "Branded": "Merchandise",
        "Loose Tea": "Niche Retail",
        "Flavours": "Low-Price Add-on",
        "Packaged Chocolate": "Slow-Moving",
    }
    for idx, c in enumerate(DATA["categories"]):
        ry = 8.9 - idx * 1.02
        bg_row = CREAM if idx % 2 == 0 else WHITE
        ax5.add_patch(patches.Rectangle((0, ry), 1.0, 0.95, facecolor=bg_row, edgecolor=LIGHT_BEIGE, linewidth=0.5))
        # Data bar inside Revenue cell
        bar_len = 0.11 * (c["Revenue"] / 270000.0)
        ax5.add_patch(patches.Rectangle((0.305, ry + 0.14), bar_len, 0.65, facecolor=CARAMEL, alpha=0.30, edgecolor="none"))

        vals = [
            c["ProductCategory"],
            str(c["SKUCount"]),
            f"${c['Revenue']:,.2f}",
            f"{c['RevenueSharePct']:.1f}%",
            f"{c['Quantity']:,}",
            f"{c['QuantitySharePct']:.1f}%",
            f"${c['ASP']:.2f}",
            roles.get(c["ProductCategory"], ""),
        ]
        for ci, (cx, val) in enumerate(zip(col_x, vals)):
            fw = "bold" if ci in (0, 2) else "normal"
            tcol = RED if (c["ProductCategory"] == "Flavours" and ci == 6) else DARK_COFFEE
            ax5.text(cx, ry + 0.47, val, color=tcol, fontsize=8.0, fontweight=fw, va="center")

    fig.savefig(OUT_DIR / "page3_product_performance.png", dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# PAGE 4: Store Performance
# ---------------------------------------------------------------------------
def render_page4():
    fig, bg = new_canvas(3, "Store Performance")

    # Top Row: 3 Store Ranking Scorecards (y = 0.695 to 0.842)
    stores = DATA["stores"]
    sw = 0.315
    store_colors = {"Hell's Kitchen": DARK_COFFEE, "Astoria": ESPRESSO, "Lower Manhattan": CARAMEL}
    for i, s in enumerate(stores):
        sx = 0.015 + i * (sw + 0.0125)
        add_card_box(bg, sx, 0.695, sw, 0.147)
        acc = store_colors[s["StoreLocation"]]
        bg.add_patch(patches.Rectangle((sx + 0.001, 0.832), sw - 0.002, 0.009, facecolor=acc, edgecolor="none", zorder=4))
        bg.text(sx + 0.014, 0.812, f"#{s['Rank']}  {s['StoreLocation'].upper()}", color=DARK_COFFEE, fontsize=11.5, fontweight="bold", va="center", zorder=4)
        bg.text(sx + sw - 0.014, 0.812, f"Hours: {s['OperatingHours']}", color=MUTED_TEXT, fontsize=8.0, ha="right", va="center", zorder=4)

        bg.text(sx + 0.014, 0.766, f"${s['Revenue']:,.2f}", color=acc, fontsize=17.5, fontweight="bold", va="center", zorder=4)
        bg.text(sx + 0.145, 0.766, f"({s['RevenueSharePct']:.1f}% Share)", color=ESPRESSO, fontsize=9.5, fontweight="semibold", va="center", zorder=4)

        bg.text(sx + 0.014, 0.720, f"Tx: {s['Transactions']:,}   |   Qty: {s['Quantity']:,}   |   ATV: ${s['ATV']:.2f}   |   Items/Tx: {s['ItemsPerTx']:.2f}",
                color=DARK_COFFEE, fontsize=8.3, va="center", zorder=4)

    # Middle-left: Monthly Revenue by Store
    add_card_box(bg, 0.015, 0.365, 0.478, 0.316, "Monthly Revenue Trend by Store", "All three locations grew >100% from Jan to Jun; Hell's Kitchen led every month")
    ax1 = fig.add_axes([0.056, 0.402, 0.418, 0.210], zorder=3)
    style_ax(ax1)
    sm = DATA["store_month_revenue"]
    m_lbls = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    for st, col, mk in [("Hell's Kitchen", DARK_COFFEE, "o"), ("Astoria", CARAMEL, "s"), ("Lower Manhattan", "#8B5A2B", "^")]:
        vals = [row[st] / 1000.0 for row in sm]
        ax1.plot(m_lbls, vals, label=st, color=col, marker=mk, linewidth=2.2, markersize=5, zorder=3)
    ax1.set_ylim(22, 62)
    ax1.set_ylabel("Revenue ($K)", fontsize=8.3, color=ESPRESSO)
    ax1.legend(loc="upper left", frameon=True, facecolor=WHITE, edgecolor=LIGHT_BEIGE, fontsize=8.2)
    # End labels for June
    hk_jun = sm[-1]["Hell's Kitchen"] / 1000.0
    ast_jun = sm[-1]["Astoria"] / 1000.0
    lm_jun = sm[-1]["Lower Manhattan"] / 1000.0
    ax1.text(5.07, hk_jun + 0.5, f"${hk_jun:.1f}K", fontsize=7.8, fontweight="bold", color=DARK_COFFEE)
    ax1.text(5.07, ast_jun - 0.5, f"${ast_jun:.1f}K", fontsize=7.8, fontweight="bold", color=CARAMEL)
    ax1.text(5.07, lm_jun - 2.3, f"${lm_jun:.1f}K", fontsize=7.8, fontweight="bold", color="#8B5A2B")
    ax1.set_xlim(-0.2, 5.65)

    # Middle-right: Hourly Sales Comparison by Store
    add_card_box(bg, 0.507, 0.365, 0.478, 0.316, "Hourly Revenue Comparison by Store", "Lower Manhattan surges 6–7 AM & drops after 6 PM; Astoria runs 7 AM–7 PM with steady afternoons")
    ax2 = fig.add_axes([0.548, 0.402, 0.418, 0.210], zorder=3)
    style_ax(ax2)
    sh = DATA["store_hour_revenue"]
    hrs = [str(row["Hour"]) for row in sh]
    for st, col, ls in [("Hell's Kitchen", DARK_COFFEE, "-"), ("Astoria", CARAMEL, "-"), ("Lower Manhattan", "#8B5A2B", "--")]:
        vals = [row[st] / 1000.0 for row in sh]
        ax2.plot(hrs, vals, label=st, color=col, linestyle=ls, marker="o", markersize=3.5, linewidth=2.0, zorder=3)
    ax2.set_ylim(0, 38)
    ax2.set_ylabel("Revenue ($K)", fontsize=8.3, color=ESPRESSO)
    ax2.set_xlabel("Hour of Day", fontsize=8.3, color=ESPRESSO)
    ax2.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor=LIGHT_BEIGE, fontsize=8.2)

    # Bottom: Product Category Performance by Store (Full-width Matrix + Grouped insights)
    add_card_box(bg, 0.015, 0.036, 0.970, 0.315, "Product Category Revenue by Store ($ & % of Store Revenue)  —  Right-click Store for Drill-Through Detail",
                 "Key Mix Gaps: Hell's Kitchen leads Coffee Beans ($18.6K) but lags Branded ($1.9K); Astoria leads Tea ($67.8K) & Drinking Choc ($26.3K); Lower Manhattan leads Bakery ($28.3K)")
    ax3 = fig.add_axes([0.025, 0.048, 0.950, 0.235], zorder=3)
    ax3.axis("off")
    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 10.5)

    sc_rows = sorted(DATA["store_category_revenue"], key=lambda r: r["Hell's Kitchen"] + r["Astoria"] + r["Lower Manhattan"], reverse=True)
    col_xs = [0.01, 0.22, 0.41, 0.60, 0.78, 0.90]
    hdrs = ["Product Category", "Hell's Kitchen (#1)", "Astoria (#2)", "Lower Manhattan (#3)", "Total Revenue", "Leader"]
    ax3.add_patch(patches.Rectangle((0, 9.4), 1.0, 0.95, facecolor=DARK_COFFEE, edgecolor="none"))
    for cx, ht in zip(col_xs, hdrs):
        ax3.text(cx, 9.88, ht, color=WHITE, fontsize=8.6, fontweight="bold", va="center")

    store_totals = {s["StoreLocation"]: s["Revenue"] for s in stores}
    for idx, r in enumerate(sc_rows):
        ry = 8.38 - idx * 1.01
        row_bg = CREAM if idx % 2 == 0 else WHITE
        ax3.add_patch(patches.Rectangle((0, ry), 1.0, 0.94, facecolor=row_bg, edgecolor=LIGHT_BEIGE, linewidth=0.5))
        hk, ast, lm = r["Hell's Kitchen"], r["Astoria"], r["Lower Manhattan"]
        tot = hk + ast + lm
        leader = max([("Hell's Kitchen", hk), ("Astoria", ast), ("Lower Manhattan", lm)], key=lambda t: t[1])[0]
        hk_tot = store_totals["Hell's Kitchen"]
        ast_tot = store_totals["Astoria"]
        lm_tot = store_totals["Lower Manhattan"]
        cells = [
            r["ProductCategory"],
            f"${hk:,.2f}  ({hk/hk_tot*100:.1f}%)",
            f"${ast:,.2f}  ({ast/ast_tot*100:.1f}%)",
            f"${lm:,.2f}  ({lm/lm_tot*100:.1f}%)",
            f"${tot:,.2f}",
            leader,
        ]
        for ci, (cx, val) in enumerate(zip(col_xs, cells)):
            fw = "bold" if (ci in (0, 4, 5) or (ci == 1 and leader == "Hell's Kitchen") or (ci == 2 and leader == "Astoria") or (ci == 3 and leader == "Lower Manhattan")) else "normal"
            tcol = CARAMEL if (r["ProductCategory"] == "Branded" and ci == 1) else DARK_COFFEE
            ax3.text(cx, ry + 0.46, val, color=tcol, fontsize=8.2, fontweight=fw, va="center")

    fig.savefig(OUT_DIR / "page4_store_performance.png", dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# DIAGRAM 5: Star Schema Data Model Diagram
# ---------------------------------------------------------------------------
def render_star_schema():
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=CREAM)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header
    ax.add_patch(patches.Rectangle((0, 0.915), 1, 0.085, facecolor=DARK_COFFEE, edgecolor="none"))
    ax.text(0.025, 0.962, "MAVEN ROASTERS  |  Power BI Star Schema Data Model", color=WHITE, fontsize=15.5, fontweight="bold", va="center")
    ax.text(0.025, 0.932, "4 Single-Direction Many-to-One Relationships  •  Dedicated Date Table (DimDate)  •  Dedicated Measures Table (_Measures)", color=CARAMEL, fontsize=9.8, fontweight="semibold", va="center")

    def draw_table(x, y, w, h, title, badge, cols, header_col=DARK_COFFEE):
        # Shadow
        ax.add_patch(FancyBboxPatch((x + 0.004, y - 0.005), w, h, boxstyle="round,pad=0.002,rounding_size=0.01", facecolor="#D8CCBC", edgecolor="none", zorder=1))
        # Card
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.002,rounding_size=0.01", facecolor=WHITE, edgecolor=ESPRESSO, linewidth=1.3, zorder=2))
        # Header band
        ax.add_patch(FancyBboxPatch((x, y + h - 0.052), w, 0.052, boxstyle="round,pad=0.002,rounding_size=0.008", facecolor=header_col, edgecolor="none", zorder=3))
        ax.text(x + 0.012, y + h - 0.026, title, color=WHITE, fontsize=11, fontweight="bold", va="center", zorder=4)
        ax.text(x + w - 0.012, y + h - 0.026, badge, color=CREAM, fontsize=7.8, fontweight="bold", ha="right", va="center", zorder=4)

        row_step = (h - 0.068) / max(len(cols), 1)
        for idx, (cname, ctype, tag) in enumerate(cols):
            cy = y + h - 0.072 - idx * row_step
            tcol = MUTED_TEXT if "Hidden" in tag else DARK_COFFEE
            fw = "bold" if ("PK" in tag or "FK" in tag or "Measure" in tag or "Hierarchy" in tag) else "normal"
            prefix = "[PK] " if ("PK" in tag and "Hidden" not in tag) else ("[PK*] " if "PK" in tag else ("[FK*] " if "FK" in tag else ("Σ " if "Measure" in tag else ("[H] " if "Hidden" in tag else "• "))))
            ax.text(x + 0.012, cy, f"{prefix}{cname}", color=tcol, fontsize=8.4, fontweight=fw, va="center", zorder=4)
            ax.text(x + w - 0.012, cy, ctype, color=CARAMEL if "PK" in tag else MUTED_TEXT, fontsize=7.6, ha="right", va="center", zorder=4)

    # Center: FactSales
    draw_table(0.365, 0.255, 0.270, 0.435, "FactSales", "FACT (149,116 rows)", [
        ("TransactionID", "Int64", "PK"),
        ("TransactionDate", "Date [Hidden]", "FK Hidden"),
        ("TimeKey", "Int64 [Hidden]", "FK Hidden"),
        ("StoreID", "Int64 [Hidden]", "FK Hidden"),
        ("ProductID", "Int64 [Hidden]", "FK Hidden"),
        ("TransactionTime", "Time", ""),
        ("TransactionQty", "Int64", ""),
        ("UnitPrice", "Currency ($)", ""),
        ("Revenue", "Currency ($)", ""),
    ], header_col=DARK_COFFEE)

    # Top-Left: DimDate
    draw_table(0.035, 0.485, 0.255, 0.395, "DimDate", "DATE TABLE (181 rows)", [
        ("Date", "Date [Official Key]", "PK"),
        ("Year / Quarter", "Int64 / Text", ""),
        ("MonthName / Short", "Text (Sorted)", ""),
        ("YearMonth", "Text (YYYY-MM)", ""),
        ("DayName / Short", "Text (Sorted)", ""),
        ("WeekdayWeekend", "Weekday / Weekend", ""),
        ("MonthNumber, DayNumber...", "Int64 [Hidden Sort]", "Hidden"),
    ], header_col=ESPRESSO)

    # Bottom-Left: DimTime
    draw_table(0.035, 0.070, 0.255, 0.355, "DimTime", "DIM (1,440 mins)", [
        ("TimeKey", "Int64 [Hidden Key]", "PK Hidden"),
        ("TimeValue", "Time", ""),
        ("Hour / Minute", "Int64", ""),
        ("HourLabel / Hour24Label", "Text (Sorted)", ""),
        ("TimePeriod", "Morning/Aft/Eve", ""),
        ("TimePeriodSort, IsOperating", "Int64 [Hidden]", "Hidden"),
    ], header_col=ESPRESSO)

    # Top-Right: DimProduct
    draw_table(0.710, 0.505, 0.255, 0.375, "DimProduct", "DIM (80 SKUs)", [
        ("ProductID", "Int64 [Hidden Key]", "PK Hidden"),
        ("ProductCategory", "Text (9 Cats)", ""),
        ("ProductType", "Text (29 Types)", ""),
        ("ProductDetail", "Text (80 SKUs)", ""),
        ("Product Hierarchy", "Cat -> Type -> Detail", "Hierarchy"),
    ], header_col=ESPRESSO)

    # Bottom-Right: DimStore
    draw_table(0.710, 0.100, 0.255, 0.335, "DimStore", "DIM (3 Stores)", [
        ("StoreID", "Int64 [Hidden Key]", "PK Hidden"),
        ("StoreLocation", "Text (NYC)", ""),
        ("City / State", "New York / NY", ""),
        ("OperatingHours", "Text", ""),
    ], header_col=ESPRESSO)

    # Top-Center: _Measures
    draw_table(0.365, 0.735, 0.270, 0.145, "_Measures", "34 DAX MEASURES", [
        ("01 Core KPIs (9) & 02 Time Intel (7)", "Folder", "Measure"),
        ("03 Product (6), 04 Store (5), 05 Dynamic (7)", "Folder", "Measure"),
    ], header_col=CARAMEL)

    # Draw Relationship Connectors (1 ---> *)
    def draw_rel(x1, y1, x2, y2, lbl1="1", lbl2="*", mid_txt=""):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=CARAMEL, lw=2.3, mutation_scale=16),
            zorder=5
        )
        ax.text(x1 + (x2 - x1) * 0.12, y1 + (y2 - y1) * 0.12 + 0.015, lbl1, fontsize=10, fontweight="bold", color=DARK_COFFEE, ha="center", zorder=6)
        ax.text(x1 + (x2 - x1) * 0.88, y1 + (y2 - y1) * 0.88 + 0.015, lbl2, fontsize=12, fontweight="bold", color=DARK_COFFEE, ha="center", zorder=6)
        if mid_txt:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mx, my + 0.016, mid_txt, fontsize=7.6, fontweight="semibold", color=ESPRESSO, ha="center",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor=CREAM, edgecolor=CARAMEL, lw=0.8), zorder=6)

    draw_rel(0.292, 0.67, 0.363, 0.60, "1", "*", "Date -> TransactionDate")
    draw_rel(0.292, 0.29, 0.363, 0.36, "1", "*", "TimeKey -> TimeKey")
    draw_rel(0.708, 0.68, 0.637, 0.56, "1", "*", "ProductID -> ProductID")
    draw_rel(0.708, 0.31, 0.637, 0.36, "1", "*", "StoreID -> StoreID")

    # Modeling Note Box at Bottom Center
    ax.add_patch(FancyBboxPatch((0.320, 0.045), 0.360, 0.165, boxstyle="round,pad=0.002,rounding_size=0.008", facecolor=LIGHT_BEIGE, edgecolor=CARAMEL, linewidth=1.1, zorder=2))
    ax.text(0.500, 0.185, "Key Modeling Best Practices Applied", color=DARK_COFFEE, fontsize=9.8, fontweight="bold", ha="center", va="center", zorder=3)
    notes = (
        "• Single-direction (1 → *) filter propagation only; zero bidirectional filters.\n"
        "• UnitPrice retained in FactSales (15 SKUs have multi-price store/promo variants).\n"
        "• Technical foreign keys & sort columns hidden from Report View.\n"
        "• DimDate marked as Official Date Table for DATEADD & TOTALMTD."
    )
    ax.text(0.335, 0.112, notes, color=ESPRESSO, fontsize=8.0, va="center", ha="left", linespacing=1.45, zorder=3)

    fig.savefig(OUT_DIR / "data_model_star_schema.png", dpi=120)
    plt.close(fig)


def main():
    render_page1()
    render_page2()
    render_page3()
    render_page4()
    render_star_schema()
    print(f"Generated 5 high-resolution PNG screenshots in {OUT_DIR}")


if __name__ == "__main__":
    main()
