# Dataset (`data/`)

The raw CSV is not committed to this repository, to keep the repo light. Download it before running the notebook.

## Source

- **Kaggle:** [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand)
- **Paper:** Antonio, N., Almeida, A. and Nunes, L. (2019), "Hotel booking demand datasets", *Data in Brief*, 22, 41-49.
- **Size:** 119,390 rows x 32 columns, `hotel_bookings.csv`, about 17 MB.
- **Coverage:** scheduled arrivals from 1 July 2015 to 31 August 2017, two Portuguese hotels (City Hotel and Resort Hotel).

## Setup

1. Download the dataset from the Kaggle link above, or with the CLI:

   ```bash
   kaggle datasets download -d jessemostipak/hotel-booking-demand
   ```

2. Extract `hotel_bookings.csv` and place it here:

   ```text
   Hotel Booking Demand Analysis/
   └── data/
       ├── README.md
       └── hotel_bookings.csv
   ```

3. Run `Hotel_Booking_Demand_Analysis.ipynb` from the project root. The notebook resolves `data/hotel_bookings.csv` first, then `hotel_bookings.csv` in the root, then one level up, so any of those placements works.
