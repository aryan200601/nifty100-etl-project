# Sprint 1 Retrospective

## What went well?
- **Environment Setup**: Successfully configured the virtual environment, installed all necessary dependencies, and set up the robust project structure required for the data engineering pipeline.
- **Data Ingestion Framework**: Created a reliable loader script (`src/etl/loader.py`) and bulk ingestion mechanism (`src/etl/load_to_db.py`) to systematically load the 12 disparate raw Excel datasets.
- **Data Quality Validator**: Built a complete suite of 16 DQ rules that proactively catches PK, FK, and business logic inconsistencies, resulting in a comprehensive `validation_failures.csv` report.
- **Unit Testing**: Normalization logic was effectively tested via Pytest with >40 tests covering various edge cases.

## What was difficult?
- **Foreign Key Constraints**: Dealing with companies (like ULTRACEMCO, WIPRO, etc.) that existed in transactional data (e.g., P&L, Balance Sheet) but were missing from the primary `companies` lookup table. To enforce SQLite's strict constraints and achieve a `foreign_key_check = 0` state, we implemented conditional filtering inside the loader.
- **Primary Key Duplicates**: Several source files contained duplicate records for the same year and company (often because of redundant or un-normalized year representations). We had to deduplicate rows prior to `to_sql` inserts to avoid `IntegrityError` transaction rollbacks.
- **Data Normalization Rules**: Determining the correct way to handle ticker symbols (e.g., `M&M`, `L&T`) versus standard alphabetic tickers took careful consideration to preserve valid characters while stripping suffixes like `.NS` and `.BO`.

## Action items for Sprint 2
- Review the `validation_failures.csv` with stakeholders to determine if we should manually backfill the missing company profiles or continue to filter their transactional data.
- Begin development of advanced financial ratios and analytics.
- Develop data visualization, reporting modules, and dashboard/API interfaces on top of the clean `nifty100.db`.
- Enhance the ETL pipeline's logging mechanism for better observability in production.
