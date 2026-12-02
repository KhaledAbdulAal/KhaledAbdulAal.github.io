# 📊 EG-SALES: 2025 E-commerce Sales & Profitability Analysis

## 📌 Project Overview
**EG-SALES** is an end-to-end data analysis project built in **Microsoft Excel** that evaluates the 2025 sales performance of a simulated Egyptian e-commerce company (6,000 orders; 5,028 delivered). The synthetic dataset is modeled after real-world Egyptian market dynamics—incorporating local seasonality (Ramadan, White Friday), regional distribution across 21 Egyptian governorates, and local payment behaviors.

### 🎯 Business Problem
> *"Sales are growing, but profit doesn't seem to be growing at the same rate. Where are we winning, and where are we losing?"*

Framed as an executive request from the Sales Manager ahead of next year's promotional budget allocation, this project identifies key profit drivers, margin leaks, regional/category return bottlenecks, and discount efficiencies.

---

## 🛠️ Tools & Methodology
* **Data Cleaning & Preparation:** Identified and resolved **23 distinct data quality issues**, including duplicate records, inconsistent text formatting, wrong date types/years, missing customer/payment attributes, invalid quantities/prices, statistical outliers, city-level governorate entries (`Mansoura` → `Daqahliya`, `Tanta` → `Gharbia`), channel casing (`Mobile app`/`website`), duplicate payment labels (`Visa` → `Credit Card`), and spelling variants across `Customer ID`s.
* **Data Modeling & Analysis:** Engineered calculated metrics (`Net Revenue` excluding shipping fees, `Gross Profit`, `Margin %`, `AOV`) using `XLOOKUP` and structured Excel Table formulas.
* **Interactive Dashboarding:** Built a dynamic executive dashboard powered by **PivotTables**, **PivotCharts**, **Slicers** (`Payment Method`, `Channel`), and an interactive **Order Date Timeline** for multi-dimensional filtering.

![EG-SALES 2025 Executive Dashboard](./Dashboard.png)

---

## 📈 Headline KPIs (2025 Performance)
| Metric | Value | Notes |
| :--- | :--- | :--- |
| **Net Revenue** | **4,719,642 EGP** | Product revenue on *Delivered* orders only (excl. shipping) |
| **Gross Profit** | **1,203,587 EGP** | ~25.50 EGP retained per 100 EGP in product revenue |
| **Overall Profit Margin** | **25.50%** | Baseline profitability benchmark |
| **Average Order Value (AOV)** | **939 EGP** | Delivered orders average (excl. shipping) |
| **Shipping Fee / Net Revenue** | **5.23%** | 246,740 EGP in customer-paid shipping on delivered orders |
| **Returned Rate** | **7.70%** | 462 of 6,000 placed orders |
| **Cancelled Rate** | **8.50%** | 510 of 6,000 placed orders (16.20% combined failure rate) |
| **Returning Customer Rate** | **73.75%*** | Measured by unique `Customer ID` (1,180 / 1,600 active IDs; *69.12%* on delivered) |

---

## 🔍 Key Findings
1. **Seasonality vs. Target Attainment:** Sales experienced a noticeable uplift during **Ramadan** and a major surge during **White Friday (November: 546,942 EGP vs. 600,000 EGP target)**. However, monthly revenue targets were met in only **1 out of 12 months** (**February**: 312,564 EGP vs. 300,000 EGP target).
2. **Product & Category Profitability:** Profitability varies widely across both high- and low-revenue products. **Smartwatch Fit (36.39%)**, **Hoodie (36.35%)**, **Blender 600W (36.33%)**, and **Body Lotion (34.67%)** lead margins, whereas **Handbag (17.42%)**, **Shampoo Pack (15.96%)**, and **Smartphone A-Series 128GB (21.77%)** operate on thinner margins. At the category level, **Home Appliances** leads in both net revenue (**1.14M EGP**) and margin (**29.95%**).
3. **Geographic, Category & Payment Return Hotspots:**
   * **Upper Egypt** recorded the highest combined return and cancellation rates: **Assiut (23.53%)**, **Beni Suef (20.44%)**, and **Minya (20.31%)**.
   * **Fashion** suffered from a disproportionately high return/cancellation rate (**24.98%**) compared to *Grocery & Household* (**10.74%**).
   * **Cash on Delivery (COD)** had a **19.54%** failure rate compared with **11.23%–13.31%** for prepaid methods (`Instapay`, `Vodafone Cash`, `Credit Card`, `Fawry`), while rates remained uniform across sales channels.
4. **Market Concentration:** **Cairo** is the primary market leader (**1,277 delivered orders**), followed by **Giza (767)** and **Alexandria (565)** across **21 standardized governorates**.
5. **Discount Margin Erosion:** Higher discount tiers steadily eroded gross margin without lifting overall quantities sold—except for modest volume increases at 25%–30% during **White Friday**. At the **30% discount tier**, average order margin turned **negative (-3.34%)**, with **57 of 85 orders sold below cost** (and **116 loss-making orders** across the 20%–30% tiers).

---

## 💡 Strategic Recommendations
1. **Cap Discounts at ≤20% & Bundle Strategically:** Eliminate blanket 25%–30% discounts that generated 112 of the 116 loss-making orders. Keep deep discounts strictly for targeted high-margin bundles during peak events like Ramadan and White Friday.
2. **Audit Fashion, Upper Egypt & COD Fulfillment:** Investigate sizing/quality drivers behind **Fashion's 24.98%** return/cancel rate, review last-mile courier SLAs in **Assiut, Beni Suef, and Minya**, and introduce order confirmation / prepaid incentives to reduce **COD failures (19.54%)**.
3. **Shift Promotional Spend to High-Margin Winners:** Reallocate marketing budget toward high-margin products (**Smartwatch Fit 36.39%**, **Hoodie 36.35%**, **Body Lotion 34.67%**) and **Home Appliances (29.95%)** to expand the **25.50%** overall profit margin.

---

## ⚠️ Limitations & Assumptions
* **Synthetic Dataset:** While patterns reflect realistic Egyptian e-commerce behavior, figures are simulated and do not represent an actual business.
* **Repeat Customer Rate (73.75%):** Measured accurately by `Customer ID` across 1,600 active IDs and 6,000 orders (rather than `Customer Name`, which shares common names across different IDs). Still elevated due to the constrained simulated customer pool.
* **Shipping Economics:** Only customer-paid shipping fees were recorded (`246,740 EGP` on delivered orders); actual carrier costs were unavailable, so shipping fees are excluded from `Net Revenue` and `Gross Profit` to avoid overstating product margins.
* **Calculation Basis:** `Net Revenue`, `Gross Profit`, and `AOV` are strictly based on **Delivered** orders (`5,028`), whereas Cancellation and Return rates reflect **All Placed Orders** (`6,000`).

---

## 📂 Repository Structure
```text
├── Excel_Project1_Ecommerce_Sales_2025.xlsm  # Cleaned data, 23-step cleaning log, PivotTables & Interactive Dashboard
├── Ecommerce_Sales_2025_Report_EN.pdf        # Executive presentation report (PDF)
├── Ecommerce_Sales_2025_Report_EN.pptx       # Executive presentation source deck (PowerPoint)
├── Dashboard.png                             # Exported snapshot of the interactive Excel dashboard
└── README.md                                 # Project documentation
```
