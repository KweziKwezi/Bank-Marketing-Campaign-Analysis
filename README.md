# Bank-Marketing-Campaign-Analysis
# Bank Marketing Campaign Analysis

Exploratory data analysis of a Portuguese bank's telemarketing campaign, investigating why clients do or don't subscribe to a term deposit and which segments respond best to outreach. Built as an end-to-end pipeline: data cleaning → feature engineering → business-focused EDA → visualization → a written business report.
Link to dashboard : https://bank-marketing-campaign-analysis-nsoslctiaka6f23jpknqfr.streamlit.app/
## Business problem

- Why do some customers subscribe to term deposits while others do not?
- Which customer groups are more likely to respond positively to marketing campaigns?

## Dataset

`bank.csv` — 11,162 client contact records, 17 fields, no missing values or duplicates.

| Group | Fields |
|---|---|
| Client profile | age, job, marital, education, default |
| Financial position | balance, housing, loan |
| Campaign contact | contact, day, month, duration, campaign |
| Prior campaign history | pdays, previous, poutcome |
| Target | deposit (yes/no) |

Overall subscription rate: **47.4%**.

Three fields carry placeholder/catch-all categories rather than true missing values, and are handled explicitly rather than dropped or imputed:
- `pdays = -1` (8,324 rows) — client never contacted in a prior campaign
- `poutcome = "unknown"` (8,326 rows) — same reason, no prior campaign to have an outcome
- `contact = "unknown"` (2,346 rows) — contact channel not recorded

## Repo contents

```
bank.csv                       # raw source data
bank_marketing_analysis.py     # full pipeline script (clean → explore → chart)
Week5Bank.ipynb                # notebook version, cell by cell
bank_cleaned.csv               # cleaned + feature-engineered output
chart_01_deposit_split.png     # subscription split
chart_02_rate_by_job.png       # subscription rate by job
chart_03_rate_by_month.png     # subscription rate by month
chart_04_age_distribution.png  # age distribution by outcome
chart_05_duration_by_outcome.png  # call duration by outcome
chart_06_contact_poutcome_heatmap.png  # contact method x prior outcome
chart_07_rate_by_balance.png   # subscription rate by balance band
chart_08_correlation_heatmap.png  # numeric feature correlations
Bank_Marketing_Report.docx     # written business report
```

## Pipeline

1. **Load** — read `bank.csv` into a DataFrame.
2. **Initial exploration** — shape, dtypes, nulls, duplicates, value counts per categorical field, quantify placeholder values.
3. **Clean & engineer features**
   - Normalize text fields (strip, lowercase)
   - Encode `pdays = -1` as an explicit `was_previously_contacted` flag, keep a clean numeric `pdays_clean` with the placeholder set to NaN
   - Binary `deposit_flag` target for aggregation
   - Chronological `month` ordering
   - `age_group` and `balance_group` bands for interpretable charting
   - `duration_min` (seconds → minutes)
4. **Business-focused aggregation** — subscription rate by job, education, contact method, month, prior-contact status, and previous campaign outcome; average call duration and contact count by outcome.
5. **Visualization** — 8 charts covering distribution, segment rates, timing, and correlations.
6. **Report** — findings and recommendations written up in `Bank_Marketing_Report.docx`.

## Key findings

- **Job & education**: students (74.7%) and retirees (66.3%) convert far above blue-collar (36.4%) and entrepreneur (37.5%) clients. Tertiary education converts at 54.1% vs 39.4% for primary.
- **Timing**: December (90.9%) and March (89.9%) convert nearly 3x better than May (32.8%) — which is also the highest-volume calling month.
- **Call quality over quantity**: subscribers got ~8.95 min calls vs ~3.72 min for non-subscribers, and were contacted *fewer* times (2.14 vs 2.84) on average.
- **Prior relationship**: clients with a successful previous campaign convert at 91.3%, vs 40.7% for first-time contacts — the strongest single signal in the data.
- **Channel**: cellular (54.3%) and telephone (50.4%) both far outperform contacts with no recorded channel (22.6%).

## Recommendations

1. Re-weight calling volume toward high-converting months (Mar, Sep, Oct, Dec) instead of high-volume, low-converting May.
2. Prioritize call quality and duration over repeat-dial frequency.
3. Build a standing re-engagement list from clients with a prior campaign success.
4. Develop segment-specific messaging for students, retirees, and tertiary-educated clients, with a distinct approach for blue-collar/entrepreneur segments.
5. Fix contact-channel data capture — 21% of records have no recorded channel, which limits measurement of channel performance.

Full detail, methodology, and business framing are in `Bank_Marketing_Report.docx`.

## Tech stack

`pandas` · `numpy` · `matplotlib` · `seaborn`

## Running it

```bash
pip install pandas numpy matplotlib seaborn
python bank_marketing_analysis.py
```

Or open `Week5Bank.ipynb` and run cells in order. Both produce `bank_cleaned.csv` and the 8 chart PNGs.
