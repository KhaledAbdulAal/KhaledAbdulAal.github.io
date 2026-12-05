# Mazaj Restaurant Sales Analysis

![Mazaj Restaurant logo](assets/mazaj_logo.jpg)

An interactive Power BI dashboard that analyses sales for **Mazaj**, a restaurant group with six branches in Cairo, Alexandria and Mansoura. The model covers 150,000 orders from January 2022 to December 2024 and is built as a star schema.

## Dashboard preview

> Screenshots coming soon. They will be added to the `screenshots/` folder and shown here.

<!-- ![Overview page](screenshots/overview.png) -->

## Business questions the dashboard answers

- How much revenue and profit does the business make, and at what profit margin?
- Which branches bring in the most revenue?
- How does revenue move over time (year, quarter, month, day)?
- Which menu categories earn the most revenue and the most profit?
- How do Dine-in, Takeaway and Delivery orders compare by order count?
- Who are the customers: how is revenue split by gender and by age group?
- What is the average order value (AOV) and which day is the peak day?

## Dashboard contents (`powerbi/Mazaj_Restaurant.pbix`)

One report page, **Overview**, 1280 x 720, with:

| Visual | Type | Fields |
|---|---|---|
| Orders, Revenue, Profit, Profit Margin, AOV, Peak Day | KPI cards | `#Orders`, `TotalRevenue`, `TotalProfit`, `ProfitMargin`, `AOV`, `Peak Day` |
| Revenue by branch | Bar chart | `dim_branch.branch_name`, `TotalRevenue` |
| Revenue by gender | Pie chart | `dim_customer.gender`, `TotalRevenue` |
| Revenue by age group | Bar chart | `dim_customer.age_group`, `TotalRevenue` |
| Revenue over time | Line chart | date hierarchy (Year, Quarter, Month, Day), `TotalRevenue` |
| Revenue and profit by category | Clustered bar chart | `dim_menu_item.category`, `TotalRevenue`, `TotalProfit` |
| Orders by order type | Column chart | `dim_order_type.order_type`, `#Orders` |
| Logo | Image | Mazaj logo |

### DAX measures

The model has six measures: `TotalRevenue`, `TotalProfit`, `#Orders`, `ProfitMargin`, `AOV` and `Peak Day`. Open the `.pbix` in Power BI Desktop to see their formulas.

## Data model

A star schema with one fact table and five dimensions.

```
dim_date ----------\
dim_branch --------\\
dim_menu_item ------>-- fact_sales
dim_order_type ----//
dim_customer ------/
```

### `fact_sales` (150,000 rows, one row per order)

| Column | Description |
|---|---|
| `order_id` | Unique order ID (`ORD-000001` ...) |
| `date_key` | Key to `dim_date` |
| `branch_key` | Key to `dim_branch` |
| `item_key` | Key to `dim_menu_item` |
| `order_type_key` | Key to `dim_order_type` |
| `customer_key` | Key to `dim_customer` |
| `quantity` | Units ordered (1 to 5) |
| `unit_price` | Price per unit |
| `discount` | Discount rate: 0%, 5%, 10% or 20% |
| `total_sales` | `quantity x unit_price x (1 - discount)` |
| `profit` | Profit for the order |

### Dimensions

| Table | Rows | Columns |
|---|---|---|
| `dim_branch` | 6 | branch_key, branch_name, city, branch_type, capacity, opened_year |
| `dim_customer` | 1,000 | customer_key, customer_id, gender, age_group, loyalty_tier |
| `dim_date` | 1,095 | date_key, full_date, day_name, month, month_name, quarter, year, is_weekend |
| `dim_menu_item` | 12 | item_key, item_name, category, price, Cost |
| `dim_order_type` | 3 | order_type_key, order_type |

## Dataset at a glance

Computed from the CSV files in `data/`:

- **Orders:** 150,000, no missing values
- **Period:** 1 January 2022 to the end of December 2024 (three full years)
- **Branches:** Zamalek, Maadi, City Stars (Cairo); Smouha, San Stefano (Alexandria); Mansoura. Dine-in and food court formats
- **Menu:** 12 items in 4 categories: Main Course, Starter, Dessert, Beverage
- **Order types:** Dine-in, Takeaway, Delivery
- **Customers:** 1,000, in 5 age groups and 4 loyalty tiers (Bronze, Silver, Gold, Platinum)
- **Total revenue:** 56,550,312, **total profit:** 26,213,796 (profit margin about 46.4%)

## Repository structure

```
mazaj-restaurant-sales-analysis/
├── powerbi/        Power BI report (.pbix)
├── data/           Fact table and dimension tables (CSV)
├── assets/         Logo
├── screenshots/    Dashboard screenshots
└── README.md
```

## How to open it

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop/) (free, Windows).
2. Open `powerbi/Mazaj_Restaurant.pbix`.
3. The CSV files in `data/` are the same tables the model is built on.

## Tools

Power BI, DAX, star schema modelling.

## Author

Khaled Abdul-Aal, data analyst. Excel, SQL, Power BI and Python.
