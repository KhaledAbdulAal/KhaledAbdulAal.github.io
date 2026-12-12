# Hotel Booking Demand Analysis

A Python analysis of the Hotel Booking Demand dataset: 119,390 bookings at two Portuguese hotels, taken from the raw property-management export to a set of revenue recommendations.

The question behind the project: a room night is perishable, so a cancellation is revenue that cannot be sold twice. Cancellations are 37.08% of the bookings in this data. The analysis asks where they come from, which ones are worth fighting, and how much of the booked money actually reaches the hotel.

**Stack:** Python (pandas, NumPy, matplotlib, seaborn, Plotly), SciPy for the statistical tests, python-pptx for the deck.

---

## Data

Source: [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) on Kaggle. 119,390 rows and 32 columns covering scheduled arrivals from July 2015 to August 2017 at a City Hotel (Lisbon) and a Resort Hotel (Algarve). The original paper is Antonio, Almeida and Nunes (2019), *Data in Brief*, 22, 41-49.

The raw CSV is **not** stored in this repository. It is public and about 17 MB, so download it from Kaggle and place it in `data/hotel_bookings.csv`. `data/README.md` has the exact steps. The notebook looks for the file in `data/`, then the project root, then one level up.

## Project layout

```text
.
├── Hotel_Booking_Demand_Analysis.ipynb   Full analysis, nine sections, outputs saved
├── reports/
│   ├── Hotel_Booking_Business_Report.pptx   14-slide executive deck built from the notebook
│   └── README.md
├── images/                                Five chart exports at 300 DPI
├── data/                                  Placeholder for the raw CSV (not included)
├── requirements.txt
├── LICENSE
└── .gitignore
```

The notebook is one pass, run top to bottom: business framing and data dictionary, loading and profiling, quality audit, cleaning, exploratory analysis across eight business areas, then descriptive statistics and five hypothesis tests.

## Results

| Metric | Result | Note |
| :--- | :--- | :--- |
| Rows / validated bookings | **119,390 / 119,208** (99.85%) | 180 zero-guest rows, one negative ADR (-EUR 6.38) and one EUR 5,400 ADR removed |
| Overall cancellation rate | **37.08%** | 95% CI [36.80%, 37.35%] |
| City Hotel | **79,162** bookings (66.41%), **41.79%** cancelled | CI [41.44%, 42.13%] |
| Resort Hotel | **40,046** bookings (33.59%), **27.77%** cancelled | CI [27.33%, 28.21%] |
| Estimated booking value | **EUR 42,708,813** | ADR x total nights, before cancellation |
| Recognised room revenue | **EUR 25,986,976** (60.85%) | Completed, non-cancelled stays only |
| Revenue lost to cancellations | **EUR 16,721,837** (39.15%) | The gap between the two lines above |
| Mean / median ADR | **EUR 101.93 / EUR 94.95** | Room revenue only |
| Average length of stay | **3.43 nights** | 3.06 City, 5.30 Resort in summer |
| Mean lead time | **104.11 days** | 144.90 days for cancelled bookings, 80.08 for the rest |

## What the analysis found

### 1. Four in ten booked euros never arrive

Gross estimated booking value across the validated sample is **EUR 42.71M**. Only **EUR 25.99M (60.85%)** converts into recognised room revenue, and **EUR 16.72M (39.15%)** is lost to cancellations. Any revenue figure that uses booked ADR without this split overstates the business by about two thirds.

### 2. The City Hotel carries the cancellations, the Resort carries the revenue

The City Hotel takes **66.41%** of bookings but realises only **56.94%** of its booked value (**EUR 14.39M** recognised against **EUR 25.27M** booked). The Resort Hotel has a third of the volume but realises **66.51%**, and delivers **EUR 11.60M**, nearly half of the group's recognised revenue, on a **27.77%** cancellation rate and longer stays.

![City Hotel vs Resort Hotel](images/hotel_comparison.png)

### 3. Lead time is the strongest single signal

Cancelled bookings carry a mean lead time of **144.90 days** against **80.08 days** for bookings that complete, and the association is the strongest in the project (Mann-Whitney U = 2,284,632,604, rank-biserial r = 0.378, p < 1e-100). Cancellation rate climbs steadily with the booking horizon:

| Lead time | 0-7 days | 8-30 | 31-90 | 91-180 | 181-365 | 365+ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cancellation rate | **9.59%** | 27.88% | 37.73% | 44.74% | 55.46% | **67.65%** |

### 4. The `Non Refund` deposit type is mostly phantom bookings

14,586 bookings are marked `Non Refund` and **99.36%** of them are cancelled, against **28.40%** for `No Deposit`. That is not a pricing effect. `Non Refund` rows are **92.88%** exact duplicates, and the `Groups` segment, **61.11%** of which cancels, is **75.05%** duplicated. These are provisional group blocks and offline agency holds released before arrival, sitting in the inventory as if they were demand.

### 5. Direct bookings are smaller but better

Travel agents and tour operators supply **82.00%** of bookings (97,749) at a **41.06%** cancellation rate and **EUR 103.35** ADR, converting **EUR 20.80M** of **EUR 36.08M** booked. Direct bookings are **12.26%** of the book, cancel at **17.49%** and pay **EUR 106.88**, converting **EUR 4.32M** of **EUR 5.46M**.

![Revenue realisation](images/revenue_analysis.png)

### 6. Past behaviour predicts the next booking

Guests who have cancelled before cancel **91.68%** of the time (6,479 bookings). Guests with a completed prior stay cancel **5.54%** (3,612). Repeat guests are **3.15%** of the book and cancel at **14.65%** against **37.80%** for first-timers (chi-square 834.53, p < 1e-100, odds ratio 3.54x). Special requests move in the same direction: **47.77%** of bookings with no request cancel, **22.04%** with one, **5.00%** with five.

![Customer behaviour](images/customer_analysis.png)

### 7. Seasonality is a Resort problem, not a group problem

Resort ADR runs from **EUR 58.24** in winter to **EUR 156.67** in summer, a **2.69x** swing, on summer stays of **5.30 nights**. City ADR moves only from **EUR 85.83** to **EUR 114.96** on flat **3.06-night** stays. Portugal is **40.67%** of the book (48,482 bookings) and cancels at **56.73%**, against **16.72%** to **20.23%** for Germany, France and the UK.

![Booking trends](images/booking_trends.png)

### 8. The headline number depends on how duplicates are treated

31,994 rows (**26.80%**) are identical across all 32 columns. The primary metrics keep them, because they are real inventory blocks. Strictly deduplicating gives a sensitivity view of **87,228** rows, a **27.52%** cancellation rate and **EUR 22.97M** of recognised revenue. The notebook reports both rather than picking one silently.

## Recommendations

1. **Replace `Non Refund` group holds with staged deposits.** 25% at 90 days and 50% at 30 days, with automatic release when a deadline is missed. That stops 14,586 near-certain cancellations from occupying inventory until the arrival date.
2. **Price the lead-time risk.** Long-horizon bookings (91 days and beyond) cancel at 44.74% to 67.65%. Apply a card guarantee or a partial prepayment above 90 days rather than a flat rate.
3. **Push direct booking.** Direct converts 79.1% of its booked value against 57.6% through agents and tour operators, at a higher ADR. A book-direct bundle aimed at the 82% intermediated share is the cheapest revenue shift available here.
4. **Separate the two properties in every report.** One cancellation rate for both hides a 41.79% City Hotel problem behind a 27.77% Resort Hotel.
5. **Build the repeat-guest loop.** 3.15% of bookings are repeat guests and they cancel at a third of the first-timer rate. Pre-arrival preference prompts also work: one special request cuts the cancellation rate by half.
6. **Package the Resort off-season.** The 2.69x ADR swing and 5.30-night summer stays leave November to March to fill with multi-night wellness, golf or remote-work offers aimed at Germany, France and the UK.

## Reproducing the analysis

The notebook is committed with its outputs saved, so every table, chart and test result can be read on GitHub without running anything. To rerun it:

```bash
git clone https://github.com/KhaledAbdulAal/KhaledAbdulAal.github.io.git
cd "KhaledAbdulAal.github.io/Projects/Python/Hotel Booking Demand Analysis — 119,390 Bookings (2015-2017)"
pip install -r requirements.txt
# download hotel_bookings.csv from Kaggle into data/
jupyter lab Hotel_Booking_Demand_Analysis.ipynb
```

Then run all cells in order. The five charts are written to `images/` at 300 DPI. A full run takes about a minute on a laptop.

## Limitations

- **Observational data.** The tests establish strong associations, not causes. Long lead time and cancellation move together; the data cannot show that shortening the horizon would prevent the cancellation.
- **Room revenue only.** Estimated booking value and recognised revenue are ADR x nights. No food and beverage, spa, parking, taxes, or OTA commission, so neither line is profit.
- **No booking or guest identifier.** 26.80% of rows are identical across all 32 columns and there is no key to tell a group block from two separate reservations, so guest-level lifetime value cannot be computed.
- **Historic window.** 2015 to 2017, two Portuguese properties, before the post-2020 shift in travel and OTA terms.
- **Engagement is a proxy.** `total_of_special_requests` measures pre-arrival commitment, not post-stay satisfaction. The dataset has no CSAT or NPS.

## Author

Khaled Abdul-Aal, data analyst. Excel, SQL, Power BI and Python. [GitHub](https://github.com/KhaledAbdulAal) · [LinkedIn](https://www.linkedin.com/in/khaled-abdul-aal-b20762246/) · [Portfolio](https://khaledabdulaal.github.io)
