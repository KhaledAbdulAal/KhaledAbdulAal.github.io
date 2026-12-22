# Phases 7 & 8: Business Insights, Root Cause Analysis & Recommendations

**Project:** Supply Chain & Logistics Analytics (DataCo Smart Supply Chain)  
**Scope:** `2015-01-01` to `2018-01-31` · `180,519` order line items · `65,752` orders (`62,897` valid, `2,855` canceled/suspected fraud) · `20,652` customers · `118` products · `164` destination countries  
**Source Evidence:** [`eda_rca_summary.json`](eda_rca_summary.json) · [`dax_validation_results.json`](dax_validation_results.json) · [`data/EDA/`](../data/EDA/)

---

## Executive Methodological Standard

To maintain senior consulting rigor, every finding in this report is explicitly classified as:
- **Observed Fact** — Directly measured count, sum, or ratio from verified data.
- **Analytical Finding** — Statistical pattern, model output, or structural relationship derived from the data.
- **Hypothesis (Requires Further Data)** — Plausible business explanation that cannot be proven from this dataset alone.
- **Recommendation** — Concrete, prioritized management action anchored to verified impact.

---

## 1. Root Cause Analysis: Why Are 57.31% of Valid Orders Late?

### Observed Facts
- Across **62,897 valid (non-canceled) orders**, **36,048 (57.31%)** are delivered after their scheduled SLA date (`15,127` advance, `11,722` exact on-time, `36,048` late).
- Late delivery rates vary **dramatically by Shipping Mode** and **hardly at all by Geography**:

| Shipping Mode | Valid Orders | Late Orders | Late Rate % | Scheduled SLA | Actual Avg Days | Avg Delay |
|---|---:|---:|---:|---:|---:|---:|
| **First Class** | 9,602 | **9,602** | **100.00%** | 1.0 d | **2.00 d** | **+1.00 d** |
| **Second Class** | 12,256 | 9,803 | **79.99%** | 2.0 d | **4.00 d** | **+2.00 d** |
| **Same Day** | 3,407 | 1,648 | 48.37% | 0.0 d | 0.48 d | +0.48 d |
| **Standard Class** | 37,632 | 14,995 | 39.85% | 4.0 d | 3.99 d | -0.01 d |

- Across all 5 global Markets, late rates sit in a razor-thin **1.13 percentage-point band**: Africa `56.55%`, LATAM `56.90%`, Europe `57.42%`, USCA `57.52%`, Pacific Asia `57.68%`.
- The monthly late rate has remained flat around **56–59% for 37 consecutive months** (`2015-01` to `2018-01`).

### Analytical Findings
- **Predictive / Variance Attribution Modeling:**
  - Logistic Regression using **`Shipping_Mode` alone** achieves **AUC = `0.7402`**. Adding 10 additional features (`Market`, `Order_Region`, `Customer_Segment`, `Payment_Type`, `Day_of_Week`, `Order_Hour`, `Items_In_Order`, `Net_Sales`, `Discount_Amount`, `Is_Full_Basket`) increases AUC by only **`+0.0031`** (to `0.7434`).
  - Random Forest (AUC = `0.7738`) attributes **`83.97%`** of grouped feature importance to **`Shipping_Mode`**, **`7.79%`** to **`Order_Hour`**, and only **`0.27%`** to **`Market`** and **`1.20%`** to **`Order_Region`**.
- **Exact Distribution Insight:** 100% of `First Class` orders (9,602/9,602) arrive in **exactly 2 days** despite a **1-day SLA**. `Second Class` distributes uniformly across 2–6 days (mean `4.00 d`) despite a **2-day SLA**.
- **SLA Recalibration Simulation (Zero CapEx):** Adjusting `First Class` SLA (`1 → 2 days`) and `Second Class` SLA (`2 → 4 days`) to match actual fulfillment capability drops reported late orders from **36,048 (`57.31%`)** → **21,551 (`34.26%`)**, eliminating **14,497 false-alarm SLA breaches (-23.05 pp)**.
- **Order Hour Bottleneck Signal:** Late rates swing **9.55 pp** between **06:00 (`52.73%`)** and **12:00 noon (`62.28%`)**.
- **Margin Impact Test:** Welch's two-sample t-test comparing Profit Margin % of late vs. on-time valid orders (`11.83%` vs. `12.29%` weighted) yields **`t = -1.531, p = 0.1259`** — **not statistically significant** at α = 0.05.

### Hypotheses Requiring Further Investigation
- **H1:** Customers paying for expedited `First Class` / `Second Class` may be experiencing higher churn or refund requests not captured in this transactional table (requires CS ticket, NPS, and return logs).
- **H2:** The 06:00 vs. 12:00 late-rate swing may reflect daily carrier pickup cutoffs or warehouse batching waves (requires warehouse scan timestamps).
- **H3:** Realized freight cost differences between `Standard`, `Second`, and `First Class` are unobserved due to missing shipping-cost data.

---

## 2. Revenue Risk Discovery: 100% of Canceled & Fraud Orders Use `TRANSFER`

### Observed Facts
- Total Canceled (`1,367`) + Suspected Fraud (`1,488`) = **2,855 orders (4.34%)**, representing **`$1,409,737.30` in Net Sales** and **`$160,482.34` in Profit** at risk.
- **Breakdown by Payment Type:**
  - `CASH` (`7,249` orders): **0 canceled, 0 fraud** (`0.00%`)
  - `DEBIT` (`25,340` orders): **0 canceled, 0 fraud** (`0.00%`)
  - `PAYMENT` (`15,086` orders): **0 canceled, 0 fraud** (`0.00%`)
  - **`TRANSFER` (`18,077` orders): `1,367` canceled (`7.56%`) + `1,488` suspected fraud (`8.23%`) = `15.79%` failure/fraud rate!**

### Analytical Finding
- **100.0% of all cancellation and suspected-fraud exposure originates inside a single payment rail (`TRANSFER`)** — despite `TRANSFER` representing only 27.5% of total order volume.

### Hypotheses Requiring Further Investigation
- **H4:** Manual bank-transfer settlement delays, lack of real-time fraud scoring, or reversible wire transfers may drive both cancellations and fraud alerts (requires payment-gateway logs and chargeback outcomes).

---

## 3. Financial Performance & Regime-Shift Analysis

### Observed Facts
- Cumulative 2015–2018 performance: **Gross Sales `$36.78M`**, **Discounts `$3.73M` (`10.14%`)**, **Net Sales `$33.05M`**, **Profit `$3.97M`**, **Margin `12.00%`**.
- Full-year trend: `2015` `$11.09M` → `2016` `$11.06M` (`-0.30%`) → `2017` `$10.61M` (`-4.03%`). Profit stayed virtually flat (`$1.32M` → `$1.31M` → `$1.30M`, `-0.46%` YoY in 2017).
- `2018` contains **January 2018 only** (`$297,952` Net Sales, Pacific Asia only).

### Analytical Finding
- The `-4.03%` Net Sales dip in 2017 is **not a demand or margin collapse** — it reflects an abrupt **October 2017 regime shift** where average basket depth drops from **`~3.0 items/order`** (`2015-01` to `2017-09`) to **`1.00 item/order`** (`2017-10` to `2018-01`).
- Additionally, markets appear in **sequential multi-quarter waves** (e.g., `2015 Q1` = 100% LATAM; `2016 Q1` = 100% Pacific Asia; `2016 Q2` = 99% USCA), meaning apparent regional YoY swings must NOT be interpreted as organic growth or decline.

---

## 4. Product Profitability & Discount Erosion

### Observed Facts
- **Top Revenue & Profit Concentration:** Only **9 SKUs** generate the vast majority of sales. `#1` SKU `Field & Stream Sportsman 16 Gun Fire Safe` accounts for **`$6.23M` (18.84% of Net Sales)** and **`$756.2K` (19.06% of Profit)**.
- **3 Net Loss-Making SKUs** (`36` line items, `$41,888` Net Sales, `-$1,390.63` net loss):
  - `SOLE E35 Elliptical`: `15` items, `$26,410` sales, **`-$965.12` (`-3.65%` margin)**
  - `Bushnell Pro X7 Jolt Slope Rangefinder`: `11` items, `$6,063` sales, **`-$255.95` (`-4.22%` margin)**
  - `SOLE E25 Elliptical`: `10` items, `$9,415` sales, **`-$169.56` (`-1.80%` margin)**
- **Item-Level Loss Exposure:** Across ALL products, **33,784 line items (18.71%)** carry negative profit totaling **`-$3,883,547.35`** — largely driven by source profit-ratio volatility rather than solely those 3 SKUs.
- **Discount Tier Erosion:**
  - `0%` discount → **`13.09%` margin** (`18.38%` loss-item rate)
  - `1–5%` → `11.71%` margin
  - `6–10%` → `12.36%` margin
  - `11–15%` → `11.93%` margin
  - `16–20%` → `11.83%` margin (`-$784.8K` combined losses with 21–25% = `20.21%` of all losses)
  - `21–25%` → **`11.65%` margin** (`-144 bps` vs. `0%`; `19.03%` loss-item rate)

### Analytical Finding & Data Quality Alert
- **Catalog Tagging Anomaly:** Several SKUs carry mismatched category labels in the source system (e.g., `Field & Stream 16 Gun Fire Safe` under **`Fishing`**, `Perfect Fitness Perfect Rip Deck` under **`Cleats`**, `Nike Men's Dri-FIT Polo` under **`Women's Apparel`**, `SOLE E25 Elliptical` under **`Basketball`**). Category-level budgeting requires cleaning this master-data taxonomy first.

---

## 5. Customer & Regional Insights

### Observed Facts
- **Customer Segments:** `Consumer` leads revenue (`$17.16M`, `51.9%`, `12.08%` margin, `$503.07` AOV), followed by `Corporate` (`$10.03M`, `30.3%`, `11.99%` margin, `$505.17` AOV) and `Home Office` (`$5.86M`, `17.7%`, `11.79%` margin, `$497.54` AOV). Average order frequency is nearly identical (`3.17–3.19` orders/customer) and late rate is uniform (`57.2–57.7%`).
- **Retention & Pareto:** **`56.98%` repeat rate** (`11,768` customers with 2+ orders); **`43.02%` one-time buyers** (`8,884`). Top 20% of customers contribute **`49.94%`** of revenue; Top 10 customers contribute only **`0.25%`** (highly fragmented B2C/SMB base).
- **Revenue ≠ Profitability Example:** `#1` revenue customer **`Mary Smith` (Corporate, 13 orders, `$9,436.61` Net Sales)** produced **`-$866.38` net profit (`-9.2%` margin)**.
- **Customer Billing Concentration:** **Puerto Rico (`7,933` customers, `38.4%`)** and **California (`3,321`, `16.1%`)** account for over half of all customers.
- **Regional Delivery & Margin Spread:**
  - Top revenue regions: `Western Europe` (`$5.30M`, `11.81%`), `Central America` (`$5.09M`, `12.10%`), `South America` (`$2.66M`, `12.60%`).
  - Lowest-margin regions (all Pacific Asia): `Eastern Asia` (`11.04%`), `Oceania` (`11.13%`), `West Asia` (`11.25%`).
  - Highest late-rate regions: `Central Africa` (`60.04%`), `East Africa` (`59.08%`), `South of USA` (`58.83%`).

---

## 6. Prioritized Business Recommendations

| Priority | Recommendation | Grounded Evidence / Impact Target | Owner | Horizon | Effort |
|---|---|---|---|---|---|
| **P1 (Immediate)** | **Recalibrate `First Class` (1→2d) & `Second Class` (2→4d) SLAs** — OR upgrade carrier service to genuinely meet promised SLAs — and audit midday (`12:00`) dispatch cutoffs. | Immediately eliminates **14,497 false-alarm late orders** (`57.31% → 34.26%` late rate) and isolates true operational exceptions. | Logistics / Ops VP | 0–30 days | Low |
| **P1 (Immediate)** | **Enforce Risk Controls & Real-Time Verification on `TRANSFER` Payments** (3DS/bank verification, pre-shipment holds, nudging to `DEBIT`/`PAYMENT`). | Targets **100% of canceled & fraud exposure** (**`2,855` orders / `$1.41M` Net Sales / `$160.5K` Profit** at risk). | Fraud / Payments | 0–60 days | Medium |
| **P2 (Short-Term)** | **Cap High Discounts (>15%) & Audit Loss-Making SKUs / Ratios** — tighten promo guardrails on `SOLE E35`, `SOLE E25`, and `Bushnell Rangefinder`, and investigate why 18.71% of line items post negative profit (`-$3.88M`). | Protects **~144 bps** margin spread observed between `0%` (`13.09%`) and `21–25%` (`11.65%`) discount tiers. | Pricing / Merchandising | 30–90 days | Medium |
| **P2 (Short-Term)** | **Instrument Missing Data Fields & Fix Product Master Taxonomy** — start logging actual freight cost per order, carrier ID, return reasons, and fix mismatched category tags (`Fire Safe` ≠ `Fishing`). | Unlocks true landed-margin profitability and accurate category P&L reporting. | Data Eng / BI | 60–120 days | Medium |
| **P3 (Strategic)** | **Launch Repeat-Retention Campaign for One-Time Buyers & Pacific Asia Margin Review** — target the `8,884` single-order buyers (`43.0%`) with post-delivery offers and review pricing/discount mix in `Eastern Asia` (`11.04%`), `Oceania` (`11.13%`), and `West Asia` (`11.25%`). | Converting even 10% of one-time buyers (`~888` customers) at `$502.71` AOV represents **~`$446K` illustrative gross order opportunity** *(hypothesis to test via A/B cohort experiment)*. | Growth / Regional GMs | 90–180 days | High |

> **Transparency Note:** The illustrative 10% conversion figure above is explicitly labeled as a **planning hypothesis** to test — it is NOT claimed as a guaranteed outcome. All historical KPIs are 100% verified from source data.
