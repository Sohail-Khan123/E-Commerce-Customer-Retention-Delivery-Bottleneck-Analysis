# Late deliveries at Olist | What reviews and repeat orders reveal

**Brazil · 2016–2018 · 99,441 orders**  
Introduction to Data Analysis · Sohail Khan and Mehran Ullah

Only **6.77% of deliveries arrived late**, yet the difference in reviews was striking. Among customers whose first eligible reviewed order arrived late, **62.6% gave one or two stars**. For on-time or early orders, that share was **9.3%**.

The difference in repeat purchasing was smaller. Within 90 days of their first delivery, approximately **8 in 1,000** customers in the late group placed another order, compared with **12 in 1,000** in the on-time or early group.

![Review scores cluster at one star for late orders and five stars for on-time orders. Repeat rates were 0.76% and 1.17%, respectively.](reports/experience.png)

The two charts use different customer groups. The review comparison uses one reviewed order per customer. The repeat-purchase comparison starts at the first delivery and requires a complete 90 days of follow-up.

[Sales](#sales-and-products) · [Delivery](#where-delays-concentrated) · [Customer value](#who-contributed-the-most-sales) · [Repeat purchases](#did-customers-buy-again) · [Evidence](#how-we-checked-the-results)

## Sales and products

| Measure | Result |
|---|---:|
| Recorded orders across all statuses | 99,441 |
| Delivered orders with item prices | 96,478 |
| Delivered item sales | R$ 13,221,498.11 |
| Average item value per delivered order | R$ 137.04 |
| Freight on delivered orders | R$ 2,198,275.64 |
| Unique customers | 96,096 |

**November 2017** led both order volume and sales, with 7,544 recorded orders and R$ 987,765 in delivered item sales. Credit cards accounted for 76,795 of 103,886 payment records (73.9%). One order could include more than one payment.

![Monthly sales, six leading categories, late delivery by state and mean review scores by timing.](reports/findings.png)

**Health and beauty** led the full period with R$ 1.23 million in sales. In November 2017, **watches and gifts** led the four categories shown below with R$ 95,292. The chart assigns sales to the purchase month. Coverage tapers off in August 2018, so the final decline cannot reliably measure demand.

![Monthly delivered sales in Brazilian reais for the four highest-selling categories.](reports/category_month.png)

## Where delays concentrated

Of 96,470 delivered orders with usable dates, **6,534 arrived after the promised calendar date**. Delivery took 12.6 days on average from purchase to arrival. The median time in transit was 7.1 days, compared with 2.2 days from purchase to carrier handoff.

![Bahia and Rio de Janeiro had the highest late rates among the eight busiest states. Transit had the longer median duration.](reports/fulfillment.png)

Among the eight busiest states, **Bahia (BA)** had the highest late rate at 12.16% across 3,256 deliveries. **Rio de Janeiro (RJ)** was close at 12.11% across 12,350 deliveries. That amounts to about 1,495 late deliveries in Rio versus 396 in Bahia. São Paulo (SP) had a lower rate of 4.49%, but its much higher volume meant **1,820 late deliveries**.

**Review promised dates and carrier routes in Rio and Bahia**, and track the total number of affected orders in São Paulo. The stage medians describe elapsed time. Identifying responsibility for a missed promise would require stage-specific targets and route data.

## Who contributed the most sales?

Across the full history, **3.12% of customers placed multiple orders**. To distinguish recent high spenders from customers with older purchases, we scored customers on recency, frequency and monetary value (RFM) as of October 17, 2018.

![Customer counts and sales shares for occasional, historically inactive, active high-value and returning segments.](reports/customer_value.png)

The **16,056 active high-value customers** represented 16.7% of customers and contributed **32.3% of delivered item sales**. Historically inactive customers contributed the largest total, R$ 5.28 million, across a much larger group. A customer could have spent heavily early in the study and still fall into that group.

The segment labels reflect purchase history at the end of the study. The “returning” segment is a subset of repeat buyers because the scoring rules assign active high-value and historically inactive customers first.

## Did customers buy again?

The first-delivery comparison asks a narrower question than the overall 3.12% repeat rate. We counted a subsequent order only when it was placed **after the first delivery** and within the specified window. We required a known delivery outcome for the first recorded order.

| Follow-up | Late first delivery | On time or early | Difference in percentage points (95% confidence interval) |
|---|---:|---:|---:|
| 90 days · 66,475 customers | 0.76% | 1.17% | −0.40 (−0.63 to −0.10) |
| 60 days · 73,158 customers | 0.63% | 0.94% | −0.31 (−0.51 to −0.05) |

We used **July 31, 2018** as the last day of reliable follow-up because daily orders fell from 187 on August 22 to four on August 30. Only 20 orders appeared in September and October combined. Using October 17 instead, the gap narrowed to 0.33 percentage points at 90 days and 0.24 at 60 days. The latter interval included zero. Differences use unrounded rates.

**Conclusion.** Delivery timing was strongly associated with customer reviews. The repeat-purchase gap was small and sensitive to the observation period. A practical next step would be to test more accurate delivery promises on high-delay routes and measure both ratings and repeat orders. Seller mix, products and geography could also explain part of the observed differences.

## How we checked the results

We combined nine anonymized CSV files from the [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). We summed items and payments separately before joining orders, selected the latest answered valid review per order and linked purchases by unique customer ID. Sales exclude freight. We left missing timestamps blank and excluded negative durations from the affected stage.

<details>
<summary>Statistical evidence and interpretation</summary>

The first eligible reviewed order for each of 92,747 customers gave a mean of **2.27 out of 5** for 6,211 late orders and **4.29** for 86,536 on-time or early orders.

| Question | Test | Result |
|---|---|---|
| Did the two review distributions differ? | Mann–Whitney U | Rank-biserial effect −0.639, p < 0.001 |
| Did scores vary across early, on-estimate and late deliveries? | Kruskal–Wallis | H = 9,122, p < 0.001 |
| Did scores tend to fall as delay increased? | Spearman correlation | Weak negative relationship, ρ = −0.178, p < 0.001 |
| Was first-delivery timing associated with another purchase? | Chi-square | 90 days, p = 0.0112 · 60 days, p = 0.0237 |

The significance threshold was 0.05. The study observes historical purchases on Olist only. It cannot establish that late delivery caused a particular rating or lost sale.

</details>

**Explore the evidence** · [Full report](reports/analysis.md) · [All states](reports/states.csv) · [Segment totals](reports/segments.csv) · [Statistical results](reports/tests.csv) · [Monthly category sales](reports/category_month.csv)

**Executed notebooks** · [Data quality](notebooks/01_quality.ipynb) · [Exploratory analysis](notebooks/02_eda.ipynb) · [Customer segments](notebooks/03_customers.ipynb) · [Hypothesis tests](notebooks/04_statistics.ipynb)

<details>
<summary>Optional setup, dashboard and data dictionary</summary>

## Reproduce on Windows

**Offline submission ZIP.** Extract the whole archive before opening the slides or starting Streamlit. The archive includes the prepared SQLite database, report, figures and executed notebooks. To use the dashboard, install the requirements and run the last command below. The original CSVs are needed only for a rebuild or source verification. To recreate the offline archive from a clean Git checkout after rebuilding, run `python src/package_submission.py`.

Use Python 3.12 and PowerShell in this folder. Download and extract the nine CSVs from the [original Olist Kaggle release](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) directly into data/raw. Retain the source attribution and consult its license before redistribution. Raw downloads and generated databases are excluded from Git.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/build.py
.venv\Scripts\python src/analyze.py
.venv\Scripts\python src/verify.py
.venv\Scripts\python -m streamlit run dashboard/app.py
```

The build replaces data/olist.sqlite after successful validation. The analysis generates the report, plots, slides, result tables and four numbered notebooks. Open the notebooks in order using a Jupyter-compatible editor and the project interpreter. Core transformations and hypothesis tests are executable in src/build.py and src/analyze.py.

The [presentation](reports/presentation.html) opens locally in a browser. Keep both linked PNG figures in the reports folder. The [Streamlit dashboard](dashboard/app.py) covers business performance, customer retention and delivery satisfaction, with a customer-state filter.

The primary retention cohorts use complete 60- and 90-day windows through July 31, 2018. August volume declines sharply near its end. The last recorded purchase on October 17 is used for sensitivity analysis and full-history RFM. Columns named full_window60 and full_window90 represent the conservative cohort. Running src/verify.py checks source totals, per-order edge cases, cutoff eligibility and displayed dashboard metrics nationwide and for Acre.

### Analytical tables

| Table | Grain and role |
|---|---|
| orders | One row per order_id. customer_id links to its customer record. customer_unique_id links purchases across time. sales and freight sum item prices and freight per order in BRL. value is delivered item sales. payment_value is tendered value. delay is signed calendar days relative to the estimate. handling, transit and duration are elapsed days. seller identifies single-seller orders. |
| customers | One row per customer_unique_id. frequency counts orders, recency measures days since last purchase and monetary sums delivered item sales. repeat60 and repeat90 mark later purchases after first delivery within a complete window. Null means ineligible. |
| items | One row per order and item sequence, enriched with product category and English translation when available. |
| payments | One row per order and payment sequence. Multiple methods can fund one order. |
| sellers | One record per seller, including state and city. |

See reports/inventory.csv for source field types, candidate keys, missingness and duplicate counts. Untranslated categories retain their Portuguese label. Missing categories receive Unknown. State summaries avoid ambiguous ZIP coordinates. Each eligible reviewed customer contributes their first reviewed classifiable delivery to statistical testing. Dashboard delivery summaries include all eligible orders. Monetary metrics exclude freight and do not account for refunds or profit.

</details>
