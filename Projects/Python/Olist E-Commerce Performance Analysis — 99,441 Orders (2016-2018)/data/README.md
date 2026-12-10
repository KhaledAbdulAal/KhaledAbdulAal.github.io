# Raw data

The raw Olist CSVs are not committed to this repository. Download the
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
from Kaggle and place these nine files in `data/raw/`:

```text
olist_customers_dataset.csv
olist_geolocation_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_order_reviews_dataset.csv
olist_orders_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
product_category_name_translation.csv
```

The notebooks read from `../data/raw/` and write the cleaned tables to
`../data/processed/`, so the folder layout matters more than the absolute path.
Row counts and integrity checks for each table are in
`reports/Data_Quality_Audit_Report.md`.
