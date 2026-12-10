# Data Quality Audit Report — Brazilian E-Commerce Dataset (Olist)

**Source Notebook:** `notebooks/02_Data_Quality_Audit.ipynb`  
**Scope:** Strictly read-only audit across all 9 raw CSV tables (`data/raw/`) covering 99,441 orders, 112,650 line items, 103,886 payments, 99,224 reviews, 32,951 products, 3,095 sellers, and 1,000,163 geolocation records.

---

## 1. Executive Summary of Data Quality Findings
Overall relational integrity in Olist is strong (`99.74%` of matched orders reconcile `price + freight_value` against `payment_value` within R$ 0.05, and `0` timestamp strings fail datetime parsing), **but** naive ingestion without grain normalization and anomaly flagging introduces severe distortions:
- **Join Fan-Out Risk:** `orders -> order_items` (`1:N`) and `orders -> order_payments` (`1:N`) inflate `payment_value` by **+26.86% (+R$ 4,299,262.59)** if merged directly.
- **Geolocation Duplication:** `261,831` exact full-row duplicates (`26.18%`), `42` coordinates outside Brazil's bounding box, and `2,044` city diacritic/formatting variants.
- **Multi-Order Reviews:** `789` `review_id`s span multiple orders (`1,603` rows), and `547` orders contain multiple review rows (`202` with differing scores).
- **Lifecycle & Timestamp Contradictions:** `166` `carrier < purchase`, `1,359` `carrier < approved`, `23` `customer < carrier`, `8` `delivered` orders missing `order_delivered_customer_date`, and `6` `canceled` orders carrying a delivery timestamp.

---

## 2. Missing Value Root-Cause Analysis

| Table | Column | Missing Count | Missing % | Root Cause & Business Interpretation |
| :--- | :--- | ---: | ---: | :--- |
| `order_reviews` | `review_comment_title` | 87,656 | 88.34% | Optional title field. Strong reporting bias: 1-star reviews have messages **76.55%** of the time vs. **31.22%** (4-star) and **35.85%** (5-star). |
| `order_reviews` | `review_comment_message` | 58,247 | 58.70% | Optional text feedback; converted to boolean indicator rather than imputed. |
| `orders` | `order_delivered_customer_date` | 2,965 | 2.98% | Expected missingness for non-delivered statuses (`shipped`: 1,107; `canceled`: 619; `unavailable`: 609; `invoiced`: 314; `processing`: 301; `created`: 5; `approved`: 2) plus **8 anomalous `delivered` orders**. |
| `orders` | `order_delivered_carrier_date` | 1,783 | 1.79% | Orders not yet handed to carrier (`unavailable`: 609; `canceled`: 550; `invoiced`: 314; `processing`: 301; `created`: 5; `approved`: 2) plus **2 `delivered` orders**. |
| `orders` | `order_approved_at` | 160 | 0.16% | `canceled` (141), `created` (5), and `14` `delivered` orders lacking approval timestamps. |
| `products` | `product_category_name`, `product_name_lenght`, `product_description_lenght`, `product_photos_qty` | 610 each | 1.85% | Incomplete catalog onboarding; these 610 SKUs account for **1,603 order items (1.42%)** and **R$ 179,535.28 (1.32% of item GMV)**, so they must be retained as `'unknown'`. |
| `products` | `product_weight_g`, `length`, `height`, `width` | 2 each | 0.01% | 2 SKUs appearing in **18 order items** (R$ 2,497.00 GMV); kept as `NaN`. |

---

## 3. Duplicates, Chronology, Domain Constraints & Reconciliation

- **Exact Row Duplicates:** `0` across 8 tables; **261,831 (26.18%)** in `geolocation`.
- **Timestamp Parsing:** `0` unparseable non-null strings across all 8 datetime columns.
- **Chronological Inversions:** `approved < purchase`: `0`; `carrier < purchase`: `166`; `carrier < approved`: `1,359`; `customer < carrier`: `23`; `customer < purchase`: `0`; `estimated < purchase`: `0`; `review_answer < review_creation`: `0`.
- **Domain Checks:**
  - `order_items`: `price <= 0` (`0`), `freight_value < 0` (`0`), `freight_value == 0` free-shipping items (`383`).
  - `order_payments`: `payment_type == 'not_defined'` (`3` rows, all R$ 0.00), `payment_installments == 0` (`2` credit card rows), `payment_value <= 0` (`9` rows: `3` `not_defined` + `6` zero-value `voucher` rows).
  - `products`: `product_weight_g == 0` (`4` SKUs), dimensions `<= 0` (`0`), raw column typos (`product_name_lenght`, `product_description_lenght`), 2 categories missing from translation table (`pc_gamer`, `portateis_cozinha_e_preparadores_de_alimentos` — 13 SKUs).
  - `geolocation`: `42` coordinates outside Brazil bounding box (`lat [-34, 6]`, `lng [-74.5, -34]`), `2,044` city spelling/accent variants collapsed via ASCII normalization.
- **Order-Level Financial Reconciliation:**
  - `775` orders have no `order_items` (`unavailable`: 603, `canceled`: 164, `created`: 5, `invoiced`: 2, `shipped`: 1).
  - `1` delivered order (`bfbd0f9bdef84302105ad712db648a6c`, items total R$ 143.46) has no `order_payments`.
  - Across `98,665` orders with both items and payments, **98,405 (99.74%)** match within R$ 0.05 (`11` differ by R$ 0.05–1.00; `249` differ by > R$ 1.00; total net diff R$ 2,870.39).

---

## 4. Tail Outliers & Analytical Treatment

| Metric | Count | Min | Median (P50) | P95 | P99 | Max | Above IQR Fence |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `order_items.price` (R$) | 112,650 | 0.85 | 74.99 | 349.90 | 890.00 | 6,735.00 | 8,427 (7.48%) |
| `order_items.freight_value` (R$) | 112,650 | 0.00 | 16.26 | 45.12 | 84.52 | 409.68 | 11,613 (10.31%) |
| `order_payments.payment_value` (R$) | 103,886 | 0.00 | 100.00 | 437.63 | 1,039.92 | 13,664.08 | 7,981 (7.68%) |
| `order_payments.payment_installments` | 103,886 | 0 | 1 | 10 | 10 | 24 | 6,313 (6.08%) |
| `products.product_weight_g` | 32,949 | 0 | 700 | 10,850 | 22,538 | 40,425 | 4,551 (13.81%) |
| `delivered.actual_delivery_days` | 96,470 | 0.53 | 10.22 | 29.27 | 46.05 | 209.63 | 4,896 (5.08%) |
| `delivered.delay_days` | 96,470 | -146.02 | -11.95 | 3.82 | 18.94 | 188.98 | 2,829 (2.93%) |

**Treatment:** Right-skewed monetary and delivery distributions represent genuine high-ticket items, multi-item baskets, and severe carrier delays rather than sensor/entry errors. **All valid records are retained**; Stage 4 & 5 pair means with **medians/IQR** and employ **non-parametric statistical tests** (Mann-Whitney U, Kruskal-Wallis H, Spearman $\rho$).
