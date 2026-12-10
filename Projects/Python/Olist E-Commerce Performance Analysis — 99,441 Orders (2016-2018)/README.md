# Olist E-Commerce Performance Analysis

A Python analysis of the Brazilian Olist marketplace dataset: 99,441 orders across 9 related tables, taken from the raw files to a set of business recommendations.

The question behind the project: revenue grew fast through 2017 and 2018, but did the customer experience keep up, and where should the business spend its next round of effort? Delivery, category quality, payment behaviour and retention each looked like plausible answers. The analysis tests them one at a time.

**Stack:** Python (pandas, NumPy, matplotlib, seaborn, Plotly), SciPy for the statistical tests, scikit-learn for the clustering.

---

## Data

Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle. 99,441 orders placed between September 2016 and October 2018, with order items, payments, reviews, products, sellers, customers, geolocation and a category translation table.

The raw CSV files are **not** stored in this repository. They are public, so download them from Kaggle and place the nine files in `data/raw/`. `data/README.md` lists the exact file names.

## Project layout

```text
.
├── notebooks/
│   ├── 01_Data_Understanding.ipynb          Schema, keys, cardinality, join fan-out proof
│   ├── 02_Data_Quality_Audit.ipynb          Missingness, duplicates, chronology, reconciliation
│   ├── 03_Data_Cleaning.ipynb               Cleaning, feature engineering, assertions
│   ├── 04_Exploratory_Data_Analysis.ipynb   Sales, customer, delivery, satisfaction and payment EDA
│   ├── 05_Statistical_Analysis.ipynb        Five hypothesis tests with assumption checks and effect sizes
│   ├── 06_RFM_Customer_Segmentation.ipynb   RFM scoring plus K-Means validation
│   └── E_Commerce_Business_Performance_Analysis_Complete.ipynb   All six stages in one notebook
├── reports/
│   ├── Data_Quality_Audit_Report.md         Standalone audit report (stage 2)
│   └── Final_Analysis_Report.pdf            Executive write-up of the whole project
├── figures/                                 10 exported charts (300 DPI)
├── data/                                    Placeholder for the raw CSVs (not included)
├── requirements.txt
└── .gitignore
```

The numbered notebooks run in order. Each one writes the cleaned tables that the next one reads.

---

## Results (delivered orders)

| Metric | Result | Note |
| :--- | :--- | :--- |
| Orders / delivered orders | **99,441 / 96,478** (97.02%) | All KPIs scoped to delivered orders via an `is_delivered` flag |
| Delivered item GMV | **R$ 13,221,498.11** | +141.1% YoY (Jan–Aug 2017 vs Jan–Aug 2018) |
| Total payment value (delivered) | **R$ 15,422,461.77** | Mean order value R$ 159.86, median R$ 105.28 |
| Unique delivered customers | **93,358** (`customer_unique_id`) | Only 3.00% (2,801) bought twice or more, spending about 2x more |
| On-time delivery rate | **91.89%** | 8.11% late (7,826 orders); median 10.22 days actual against 23.23 days estimated |
| Mean review score | **4.16 / 5** (median 5.0) | 78.94% gave 4–5 stars, 12.77% gave 1–2 stars |

## What the analysis found

### 1. Grain first: a naive join inflates revenue by 26.86%

`orders` relates one-to-many to both `order_items` and `order_payments`, so joining all three before aggregating duplicates money. The notebook measures the damage rather than assuming it: the naive join expands 99,441 orders to 117,601 rows and inflates `payment_value` by **R$ 4,299,262.59 (+26.86%)**, and item GMV by 4.54%. Pre-aggregating each child table to exact `order_id` grain reconciles to **R$ 0.00** against the raw totals.

The same stage separates `customer_id` (99,441 order-level links) from `customer_unique_id` (96,096 real buyers), deduplicates reviews across 547 multi-review orders and 789 review IDs that span several orders, and reduces geolocation from 1,000,163 rows to 19,010 clean zip-prefix centroids after removing 261,831 exact duplicates and 42 coordinates outside Brazil.

### 2. Growth was real, and it was concentrated

Delivered orders grew **+139.9%** year over year (Jan–Aug 2017 vs Jan–Aug 2018), with Black Friday as the single spike: November 2017 carried 7,289 orders and R$ 987.8k in GMV. Revenue is unusually concentrated even for a marketplace: **18 of 74 categories (24.3%) produce 80% of GMV**, led by `health_beauty` (9.33%) and `watches_gifts` (8.82%).

![Monthly GMV and order volume](figures/01_monthly_gmv.jpg)

### 3. Late delivery is the main driver of bad reviews

Median delivery is 10.22 days against an estimate of 23.23 days, so Olist usually beats its own promise. The problem is the tail: Nordeste runs at **14.33% late** and Rio de Janeiro at **13.47% across 12,350 orders**. Where delivery misses, satisfaction falls sharply, from a mean score of 4.30 on early orders to **2.32 for 4–7 days late** and **1.73 beyond 7 days**, where 78.3% of reviews are 1–2 stars.

![Delivery delay and review score](figures/05_satisfaction_late.jpg)

The Mann-Whitney test on the same split gives U = 5.25 × 10⁸, p < 10⁻³⁰⁰, Cohen's d = 1.4458 and a rank-biserial correlation of 0.5538 (mean score 4.29 on time against 2.57 late).

### 4. Some categories disappoint beyond delivery

After controlling for lateness, `bed_bath_table` (18.08% low reviews, z = +8.53) and `furniture_decor` (17.97%, z = +7.12) still over-index on 1–2 star reviews (χ² = 307.70, p = 2.93 × 10⁻⁵⁷, Cramér's V = 0.0597). The correlation between a category's late rate and its low-review rate is weak (ρ = 0.44, p = 0.105), so delivery alone does not explain it. Product expectations, specifications and packaging are the more likely causes.

### 5. Payment method and region shape the basket

Credit card orders have a higher median value (R$ 109.21) than boleto (R$ 93.78), debit card (R$ 89.62) or voucher (R$ 70.38), though the effect is small (Kruskal-Wallis ε² = 0.0094). Installments matter far more: orders paid in 2 or more instalments carry nearly double the median value, R$ 133.35 against R$ 67.74 for a single payment (Spearman ρ = 0.4768).

Regional ticket differences are mostly freight, not merchandise. Norte's median order of R$ 142.49 against Sudeste's R$ 99.90 is driven by freight (ε² = 0.15874) roughly 40 times more strongly than by product spend (ε² = 0.00398), which points at logistics cost rather than purchasing power.

### 6. Almost nobody comes back

97.00% of delivered buyers place exactly one order, so frequency quintiles break down and the segmentation uses Recency and Monetary quintiles with discrete frequency tiers instead. The rule-based segments were cross-checked against K-Means with k = 4 (silhouette 0.395).

- **Potential Loyalists:** 23.45% of buyers, 33.52% of revenue (R$ 5.17M), 21,888 customers.
- **At Risk:** 39.71% of buyers, R$ 5.96M, including 947 lapsed repeat buyers worth R$ 288.8k in past spend.

![RFM segments](figures/09_rfm_segments.jpg)

## Recommendations

1. **Logistics and seller operations.** Enforce a 48-hour seller dispatch SLA and audit carriers in Rio de Janeiro and the Nordeste. Halving late orders, about 3,900 orders, prevents an estimated 2,100–2,500 low reviews and lifts the overall rating toward 4.23.
2. **CRM and retention.** Run Day-14 and Day-45 post-delivery triggers for the 21,888 Potential Loyalists. A 5% repeat conversion at the R$ 162 median ticket adds roughly R$ 177k of incremental GMV.
3. **Supply chain and pricing.** Recruit regional sellers and hubs in the Nordeste, and use tiered free-shipping thresholds to offset the R$ 27–31 freight penalty outside the Sudeste.
4. **Merchandising and checkout.** Standardise specifications and packaging for `bed_bath_table` and `furniture_decor`, show split-shipment notices when an order comes from several sellers, and replace padded delivery estimates with route-level ETAs.

## Reproducing the analysis

The notebooks are committed with their outputs saved, so every table, chart and test result can be read on GitHub without running anything. To rerun them from scratch:

```bash
git clone https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io.git
cd "KhaledAbdulAal.github.io/Projects/Python/Olist E-Commerce Performance Analysis — 99,441 Orders (2016-2018)"
pip install -r requirements.txt
# download the 9 CSVs from Kaggle into data/raw/
jupyter lab notebooks/01_Data_Understanding.ipynb
```

Run the notebooks in order from `01` to `06`. Each stage writes its outputs to `data/processed/`, which the next stage reads. The combined notebook repeats all six stages end to end and is the fastest way to see the whole analysis.

## Limitations

- **Observational data.** The statistical tests establish strong associations, not randomised causal effects. The review-score drop on late orders is consistent with a causal reading but not proof of one.
- **Truncated window.** The data ends in October 2018, so repeat-purchase rates are cut off at the edges of the observation period and understate lifetime behaviour.
- **No cost data.** The public dataset has no COGS, marketplace commission or marketing spend, so GMV and payment value are not margin or profit.
- **Self-selected reviews.** Review scores are given voluntarily, so they are not a random sample of buyers and category comparisons lean toward buyers who chose to respond.

## Author

Khaled Abdul-Aal, data analyst. Excel, SQL, Power BI and Python.
