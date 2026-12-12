# Olist customer retention and delivery bottlenecks

Historical semester project by Sohail Khan and Mehran Ullah. Open [the analysis](reports/analysis.md) or [the slide deck](reports/presentation.html) after generating results. Open the HTML slides in a browser and use Page Down to advance. Keep findings.png beside the deck.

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

## Submission evidence

The report answers the six research questions in the proposal. See the monthly category series for sales trends, the regional and stage summaries for bottlenecks, the review tests for satisfaction, the customer segment table for historical value, and the cutoff comparison for subsequent purchasing. The presentation is an offline HTML deck with two adjacent PNG figures. The four executed notebooks include source-grain checks, exploratory comparisons, RFM reconstruction and hypothesis tests.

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
