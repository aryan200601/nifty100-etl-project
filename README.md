# Nifty100 ETL Project

## Objective
Load 12 source Excel files into SQLite database and validate using 16 Data Quality Rules.

## Deliverables
- nifty100.db
- schema.sql
- load_audit.csv
- validation_failures.csv

## Technologies
- Python
- Pandas
- SQLite
- Pytest

## How to Run

1. Install requirements

pip install -r requirements.txt

2. Create database

python src/etl/create_db.py

3. Load data

python src/etl/load_to_db.py

4. Run validation

python src/etl/validator.py

5. Run tests

pytest