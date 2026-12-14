# Maven Roasters — Business Insights & Strategic Recommendations

> [!IMPORTANT]
> **Analytical Scope & Profit Limitation Notice:** The Maven Analytics Coffee Shop Sales dataset (`149,116` transactions, Jan–Jun 2023) contains point-of-sale revenue, quantity, and unit price data, **but does not include product cost (COGS), operating expenses, labor costs, or profit margins**. Accordingly, this report does **not** fabricate or estimate profit margins; all performance evaluations are anchored on **top-line revenue, transaction volume, unit volume, average transaction value (ATV), and average selling price (ASP)**.

---

## 1. Executive Summary & Answers to Core Business Questions

### A. Sales Performance Analysis
- **Total Revenue Generated:** **`$698,812.33`** across 181 operating days (`$3,860.84` average daily revenue).
- **Total Transactions Completed:** **`149,116`** (`823.8` average daily transactions).
- **Total Quantity Sold:** **`214,470` units**.
- **Average Transaction Value (ATV):** **`$4.69`** (`$4.6864`).
- **Average Quantity per Transaction:** **`1.44` units** (`1.4383`).
- **Average Selling Price (ASP):** **`$3.26`** (`$3.2583`).
- **Six-Month Trajectory & Highest/Lowest Months:** Revenue more than doubled over H1 2023, surging **`+103.83%`** from January (`$81,677.74`) to June (`$166,485.88`).
  - **Highest Month:** **June 2023** (`$166,485.88`, `35,352` tx, `50,942` units, `$5,549.53/day`).
  - **Lowest Month:** **February 2023** (`$76,145.19`, `16,359` tx, `23,550` units).

| Month | Revenue | MoM Rev Change | MoM Rev Growth % | Transactions | MoM Tx Growth % | Days | Daily Avg Rev | Running Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **January** | `$81,677.74` | — | — | `17,314` | — | `31` | `$2,634.77` | `$81,677.74` |
| **February** | `$76,145.19` | `-$5,532.55` | **`-6.77%`** | `16,359` | `-5.52%` | `28` | `$2,719.47` | `$157,822.93` |
| **March** | `$98,834.68` | `+$22,689.49` | **`+29.80%`** | `21,229` | `+29.77%` | `31` | `$3,188.22` | `$256,657.61` |
| **April** | `$118,941.08` | `+$20,106.40` | **`+20.34%`** | `25,335` | `+19.34%` | `30` | `$3,964.70` | `$375,598.69` |
| **May** | `$156,727.76` | `+$37,786.68` | **`+31.77%`** | `33,527` | `+32.33%` | `31` | `$5,055.73` | `$532,326.45` |
| **June** | `$166,485.88` | `+$9,758.12` | **`+6.23%`** | `35,352` | `+5.44%` | `30` | `$5,549.53` | `$698,812.33` |

> **Key Insight #1 — The February "Illusion" & Spring Acceleration:** Although February shows a `-6.77%` total revenue dip, normalizing for its 28-day calendar reveals that **daily average revenue actually grew `+3.21%`** (`$2,634.77/day` → `$2,719.47/day`). Growth accelerated sharply from March through May (`+29.8%`, `+20.3%`, `+31.8%` MoM), driven almost entirely by transaction volume expansion (`+104.2%` from Jan to Jun) while ATV remained rock-steady between `$4.65` and `$4.72`.

---

### B. Time-Based Analysis
- **Highest-Revenue Day of Week:** **Monday** (`$101,677.28`, `$3,910.66/day`), narrowly ahead of **Friday** (`$101,373.00`, `$3,898.96/day`).
- **Highest-Transaction Day of Week:** **Friday** (`21,701` tx, `834.7` tx/day), followed by **Thursday** (`21,654` tx) and **Monday** (`21,643` tx).
- **Lowest Day of Week (Total vs Daily Avg):** **Saturday** has the lowest raw total (`$96,894.48`) partly because Jan–Jun 2023 contains `25` Saturdays vs `26` of every other weekday; on a per-day basis, **Sunday** is lowest (`$3,781.94/day`), while Saturday averages `$3,875.78/day` (higher than Tue, Wed, and Sun!).
- **Busiest Hours of the Day:**
  - **#1 Peak Hour:** **10:00 AM** (`$88,673.39`, `18,545` tx, `12.69%` of total revenue).
  - **#2 Hour:** **09:00 AM** (`$85,169.53`, `17,764` tx, `12.19%`).
  - **#3 Hour:** **08:00 AM** (`$82,699.87`, `17,654` tx, `11.83%`).
  - **Core Focus Window (8:00–10:59 AM):** Generates **`$256,542.79` (`36.71%` of all revenue)** and **`53,963` transactions (`36.19%`)** in just 3 hours!
- **Sales Throughout the Day (Daypart Breakdown):**
  - **Morning (`06:00–11:59`):** `$388,288.67` (**`55.56%`** of revenue | `81,751` tx | `$4.75` ATV)
  - **Afternoon (`12:00–16:59`):** `$204,720.83` (**`29.30%`** of revenue | `44,427` tx | `$4.61` ATV)
  - **Evening (`17:00–20:59`):** `$105,802.83` (**`15.14%`** of revenue | `22,938` tx | `$4.61` ATV)
- **Weekday vs. Weekend Comparison:**
  - **Raw Totals:** Weekdays generate `$503,587.54` (`72.06%`, `130` days) vs Weekends `$195,224.79` (`27.94%`, `51` days).
  - **Normalized Daily Performance:** **`$3,873.75/day`** (`827.0` tx/day, `$4.68` ATV) on Weekdays vs **`$3,827.94/day`** (`815.8` tx/day, `$4.69` ATV) on Weekends — only a **`1.18%` difference**! Even the hourly curve mirrors weekdays, peaking at 10 AM on both (`$488.88/day` weekday vs `$492.53/day` weekend).

---

### C. Product Performance Analysis
- **Revenue & Volume by Category:**

| Category | SKUs | Revenue | Rev Share % | Qty Sold | Qty Share % | ASP | ATV |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Coffee** | `21` | `$269,952.45` | **`38.63%`** | `89,250` | **`41.61%`** | `$3.02` | `$4.62` |
| **Tea** | `16` | `$196,405.95` | **`28.11%`** | `69,737` | **`32.52%`** | `$2.82` | `$4.32` |
| **Bakery** | `11` | `$82,315.64` | **`11.78%`** | `23,214` | `10.82%` | `$3.55` | `$3.61` |
| **Drinking Chocolate** | `4` | `$72,416.00` | **`10.36%`** | `17,457` | `8.14%` | `$4.15` | `$6.31` |
| **Coffee beans** | `10` | `$40,085.25` | `5.74%` | `1,828` | `0.85%` | **`$21.93`** | `$22.87` |
| **Branded** | `3` | `$13,607.00` | `1.95%` | `776` | `0.36%` | `$17.53` | `$18.22` |
| **Loose Tea** | `8` | `$11,213.60` | `1.60%` | `1,210` | `0.56%` | `$9.27` | `$9.27` |
| **Flavours** | `4` | `$8,408.80` | `1.20%` | `10,511` | **`4.90%`** | **`$0.80`** | `$1.24` |
| **Packaged Chocolate** | `3` | `$4,407.64` | `0.63%` | `487` | `0.23%` | `$9.05` | `$9.05` |

- **Top Revenue Generators:**
  1. `Sustainably Grown Organic Lg` (Drinking Chocolate) — **`$21,151.75`** (`4,453` units)
  2. `Dark chocolate Lg` (Drinking Chocolate) — **`$21,006.00`** (`4,668` units)
  3. `Latte Rg` (Coffee) — **`$19,112.25`** (`4,497` units)
  4. `Cappuccino Lg` (Coffee) — **`$17,641.75`** (`4,151` units)
  5. `Morning Sunrise Chai Lg` (Tea) — **`$17,384.00`** (`4,346` units)
  *(Top 6–10: `Latte` `$17,257.50`, `Jamaican Coffee River Lg` `$16,481.25`, `Sustainably Grown Organic Rg` `$16,233.75`, `Cappuccino` `$15,997.50`, `Brazilian Lg` `$15,109.50`.)*
- **Top 10 Best-Selling Products by Volume:** Led by **`Earl Grey Rg` (`4,708` units)**, `Dark chocolate Lg` (`4,668`), `Morning Sunrise Chai Rg` (`4,643`), `Latte` (`4,602`), `Peppermint Rg` (`4,564`), `Columbian Medium Roast Rg` (`4,547`), `Traditional Blend Chai Rg` (`4,512`), `Latte Rg` (`4,497`), `Our Old Time Diner Blend Sm` (`4,484`), and `Serenity Green Tea Rg` (`4,477`).
- **High-Volume, Low-Revenue Paradox:**
  - **`Flavours`** (syrup shots) is the **#5 category by volume** (`10,511` units = `4.90%` of all units) yet generates only **`1.20%` of revenue (`$8,408.80`)** due to its `$0.80` unit price.
  - At the SKU level, **`Earl Grey Rg`** (`4,708` units, #1 in volume) yields only `$11,770.00` (ASP `$2.50`), and **`Our Old Time Diner Blend Sm`** (`4,484` units, #9 in volume) yields only `$8,968.00` (ASP `$2.00`) — less than half the revenue of `Dark chocolate Lg` (`$21,006.00`) on similar unit volume.
- **Bottom 10 Products by Sales Volume:** All 10 are packaged retail SKUs selling `118`–`153` units total (`< 1 unit/day` chain-wide), led at the bottom by `Dark chocolate` (Packaged Chocolate, `118` units / `$755.20`), `Spicy Eye Opener Chai` (Loose Tea, `122` units / `$1,335.90`), `Guatemalan Sustainably Grown` (Coffee beans, `134` units / `$1,340.00`), and `Earl Grey` (Loose Tea, `142` units / `$1,270.90`).

---

### D. Store Performance Analysis

| Rank | Store Location | Revenue | Rev Share % | Transactions | Qty Sold | ATV | Items/Tx | Observed Hours |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Hell's Kitchen** | **`$236,511.17`** | **`33.84%`** | **`50,735`** | `71,737` | `$4.66` | `1.41` | `6:00 AM – 8:59 PM` |
| **2** | **Astoria** | `$232,243.91` | `33.23%` | `50,599` | `70,991` | `$4.59` | `1.40` | `7:00 AM – 7:59 PM` |
| **3** | **Lower Manhattan** | `$230,057.25` | `32.92%` | `47,782` | **`71,742`** | **`$4.81`** | **`1.50`** | `6:00 AM – 8:59 PM` |

- **Monthly Trajectory:** All three stores grew `>100%` from Jan to Jun; Hell's Kitchen led every single month (`$27.8K` Jan → `$57.0K` Jun).
- **Distinct Store Peak-Hour Profiles:**
  - **Lower Manhattan (Commuter Financial Hub):** Surges earlier than any other store (`$14,369` at 6 AM and `$28,537` at 7 AM — nearly `2x` Hell's Kitchen at 6–7 AM), peaks at 10 AM (`$30,641`), and then **collapses after 6 PM** (`$737` at 7 PM and `$299` at 8 PM). It achieves the **highest ATV (`$4.81`) and basket size (`1.50` items/tx)**.
  - **Hell's Kitchen:** Peaks sharply from **8–10 AM** (`$31.5K`–`$33.6K/hr`), softens midday (`$11.3K`–`$12.3K/hr`), and retains solid evening traffic through 7 PM (`$10.8K`).
  - **Astoria (Residential Neighborhood Profile):** Opens 1 hour later (`7:00 AM`) and closes 1 hour earlier (`7:59 PM`), missing 6 AM and 8 PM completely — yet achieves `$232.2K` (only `1.8%` behind #1!) because its **afternoon and evening demand (12 PM–7 PM) stays remarkably strong at `$15.2K–$16.9K/hr`**, outperforming both Manhattan stores every single hour from 12 PM to 7 PM!
- **Best Categories by Store:**
  - **Hell's Kitchen** leads **`Coffee` (`$91,223`)**, **`Coffee beans` (`$18,635`, nearly 2x Astoria)**, **`Loose Tea` (`$4,461`)**, and **`Packaged Chocolate` (`$1,699`)** — yet severely trails in **`Branded` (`$1,942` vs `$6,208` Lower Manhattan / `$5,457` Astoria)**.
  - **Astoria** leads **`Tea` (`$67,840`, `29.2%` of store revenue)** and **`Drinking Chocolate` (`$26,335`)**.
  - **Lower Manhattan** leads **`Bakery` (`$28,329`)**, **`Branded` (`$6,208`)**, and **`Flavours` (`$3,767`)**.

---

## 2. Prioritized Business Recommendations

| Priority | Initiative | Evidence from Data | Recommended Action |
| :---: | :--- | :--- | :--- |
| **1 (High)** | **Rebalance Store Operating Hours & Shift Staffing** | Lower Manhattan averages only `$737` (7–8 PM) and `$299` (8–9 PM) vs Astoria earning `$16,944` at 7 PM with zero 6 AM or 8 PM service. | **Close Lower Manhattan at 7:00 PM** (or test 6:30 PM on weekdays) to cut low-yield evening labor; **pilot a 6:00 AM opening and 8:00 PM extension at Astoria** where neighborhood demand remains `$16.9K/hr` right up to closing. Align 55%+ of barista labor to **7:30–10:30 AM** across all stores. |
| **2 (High)** | **Boost Bakery Attach Rate & Size Upsells During Peak Rush** | Overall `Items/Tx` is `1.44`, Bakery attach is only `~15%` of total tx (`22,796` / `149,116`), and Large Hot Chocolate/Espresso SKUs anchor the Top 10 revenue list while `Earl Grey Rg` & `Diner Blend Sm` dilute ASP. | Train POS cashiers on **one-tap morning pastry bundles** (Coffee/Tea + Croissant/Scone) and **+$0.50–$0.75 size upgrades** (`Sm/Rg → Lg`), especially targeting Lower Manhattan morning commuters and Astoria tea drinkers. |
| **3 (Medium)** | **Fix Hell's Kitchen Branded Merchandising Gap** | Hell's Kitchen is #1 in revenue (`$236.5K`) and #1 in specialty Coffee Beans (`$18.6K`), yet sells **`69%` less Branded merchandise (`$1,942`)** than Lower Manhattan (`$6,208`). | Audit shelf placement and visual display of *I Need My Bean!* mugs, latte cups, and T-shirts at Hell's Kitchen; cross-bundle a discounted mug with whole-bean purchases. |
| **4 (Medium)** | **Audit & Standardize Multi-Price POS Governance** | `15` SKUs carry `2–4` different prices (including `~25%` Lower Manhattan bakery price spikes and `$12–$28` variance on `Organic Decaf Blend`). | Standardize POS price books across locations (or explicitly codify intentional location-tier pricing) and fix raw spelling typos (`Jamacian`, `Columbian`) in the master POS catalog. |
| **5 (Low)** | **Rationalize or Repackage Slow-Moving Retail SKUs** | Bottom 10 retail packaged items (`Packaged Chocolate`, `Loose Tea`, select beans) move `< 1 unit/day` chain-wide (`118–153` units in 6 months). | Pair slow-moving `Loose Tea` and `Packaged Chocolate` into **sample/gift bundles** near registers or trim low-turn SKUs to free shelf space. |
