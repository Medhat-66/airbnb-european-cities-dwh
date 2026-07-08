# Airbnb Prices in European Cities — End-to-End Data Warehouse

An end-to-end Data Warehouse project built using the **Medallion Architecture**
(Bronze → Silver → Gold) on the "Airbnb Prices in European Cities" dataset
(source: Kaggle).

## Architecture Overview 

## Layer Details

### 1. Bronze Layer
- Script: `1_bronze_layer/bronze_ingest.py`
- Reads all 20 raw CSV files from `data/raw/` (10 cities x weekday/weekend)
- Adds lineage metadata columns only: `source_city`, `source_day_type`,
  `source_file_name`, `ingestion_timestamp`
- No cleaning, no type coercion — raw snapshot as-is
- Output: `data/bronze/bronze_listings.csv` and `.parquet`

### 2. Silver Layer
- Script: `2_silver_layer/silver_clean.py`
- Drops unused columns (`Unnamed: 0`)
- Standardizes categorical text (lowercase, trimmed)
- Enforces correct data types (bool/int/float)
- Removes duplicate rows
- Filters price outliers (1st–99th percentile of `realSum`)
- Adds derived feature: `price_per_person`
- Output: `data/silver/silver_listings.csv` and `.parquet`

### 3. Gold Layer
- SQL: `3_gold_layer/build_star_schema.sql`
- Runner: `3_gold_layer/run_gold_build.py` (executes the SQL via DuckDB)
- Builds a star schema:
  - `dim_city` — city, average lat/lng, listing count
  - `dim_room_type` — room type, shared/private flags
  - `dim_day_type` — weekday/weekend
  - `fact_listings` — price and all numeric attributes, linked to dimensions
    via foreign keys
- Output: `data/gold/airbnb_gold.duckdb`

### 4. Power BI Dashboard
- Connect Power BI to `data/gold/airbnb_gold.duckdb`
- Build relationships based on the star schema (fact table to each dimension)
- Suggested visuals: price distribution by city, correlation view, map of
  listings, filters by room type/host attributes
- Save final report as `4_powerbi_dashboard/airbnb_dashboard.pbix`

### Other Scripts
- `other_scripts/eda_queries/quick_eda.py` — quick exploratory analysis on
  Bronze data (nulls, duplicates, correlation with price, rows per city)
- `other_scripts/scraping_notebooks/` — Selenium-based scraping attempt for
  supplementary features (amenities, reviews, host type, property type,
  cleaning fee, location details, availability), since correlation between
  price and existing features was found to be weak

#### Scraping Attempt — Findings

A full Selenium scraping pipeline was built (`7-Scrape_Airbnb.ipynb` +
`scraping_helpers.py`) to collect: listing name, price (with currency
normalization), superhost status, guest favorite flag, rating, review count,
property type, amenities count, cleaning fee, location details, and an
availability note — for 10 European cities filtered to Entire home/apt
listings with 2 bedrooms.

**Validation on a sandbox site**: the scraping logic itself (open listing
links in new tabs, extract fields, close tab, return to search results,
aggregate into a DataFrame, export to CSV) was confirmed fully working by
testing against `books.toscrape.com`, a site with no anti-bot protection —
5/5 items scraped correctly on the first run
(`other_scripts/scraping_notebooks/test_scraping_sandbox.py`).

**First attempt on airbnb.com directly** (standard Selenium ChromeDriver)
consistently triggered anti-bot protection: pages reloaded repeatedly
instead of settling, and no listing data could be extracted.

**Second attempt using `undetected-chromedriver`** (a library that removes
common automation fingerprints) successfully bypassed the reload loop —
real listing pages loaded normally across all 10 target cities, with no
CAPTCHA or blocking observed. However, the browser session became unstable
after opening 1–2 listing tabs per city (`InvalidSessionIdException`,
consistent with known stability issues in `undetected-chromedriver` when
opening multiple tabs in rapid succession), causing the run to end early
with **11 listings collected** out of a 500-listing target (50 per city).
A few of these 11 rows also captured search-results page text instead of
the listing page (visible as `Name` values like "Search results; Over
1,000 homes in ...") because the session crashed mid-navigation before the
listing page fully loaded. The raw output is saved at
`other_scripts/scraping_notebooks/transformed_data/Airbnb_Scraped_Data.csv`
for reference.

**Conclusion**: the scraping methodology is sound, and `undetected-chromedriver`
successfully solved the anti-bot reload issue — but reliable large-scale
scraping of Airbnb would require a more resilient browsing strategy (e.g.
reusing a single tab per listing instead of opening many tabs, adding
retry/backoff logic around session crashes, and possibly residential
proxies), which falls outside the scope of this portfolio project.
Recommended alternatives for extending this dataset in the future:
- **Inside Airbnb** (insideairbnb.com) — a free, publicly available dataset
  with detailed listing-level data (amenities, reviews, availability
  calendars) collected in compliance with Airbnb's public data policies.
- The official **Airbnb API** (partner access required) for any production
  use case.

## How to Run (in order)

```bash
# 1. Install dependencies
py -3.12 -m pip install pandas pyarrow duckdb

# 2. Place the 20 Kaggle CSV files in data/raw/

# 3. Run Bronze ingestion
py -3.12 1_bronze_layer/bronze_ingest.py

# 4. Run Silver cleaning
py -3.12 2_silver_layer/silver_clean.py

# 5. Build Gold star schema
py -3.12 3_gold_layer/run_gold_build.py

# 6. Optional: run EDA
py -3.12 other_scripts/eda_queries/quick_eda.py

# 7. Open Power BI and connect to data/gold/airbnb_gold.duckdb
```

## Notes

- Data files under `data/` are not committed to GitHub (see `.gitignore`);
  only code, SQL, and the final `.pbix` are tracked.
- Initial EDA showed weak correlation (max ~0.29) between `realSum` (price)
  and existing numeric features, motivating the planned scraping phase for
  additional features such as amenities, number of reviews, host type,
  detailed rating, availability, and cleaning/service fees.
=======
# airbnb-european-cities-dwh
>>>>>>> b1035596d242fe06b411cae00832a9bd4e9885a0
