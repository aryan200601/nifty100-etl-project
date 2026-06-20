import pandas as pd
from pathlib import Path
from src.etl.normaliser import normalize_year, normalize_ticker

RAW_DIR = Path("C:/Users/Dell/OneDrive/personal/my codes/bluestock_internship/nifty100_project/data/raw")

def load_excel(file_name, header=0):
    path = RAW_DIR / file_name
    if not path.exists():
        print(f"File not found: {path}")
        return pd.DataFrame()

    df = pd.read_excel(path, header=header)
    
    # Normalize columns if they exist
    if 'year' in df.columns:
        df['year'] = df['year'].apply(normalize_year)
    elif 'Year' in df.columns:
        df['Year'] = df['Year'].apply(normalize_year)
        
    if 'company_id' in df.columns:
        df['company_id'] = df['company_id'].apply(normalize_ticker)
    if 'id' in df.columns and file_name == "companies.xlsx":
        # The id in companies is the ticker
        df['id'] = df['id'].apply(normalize_ticker)
        
    print(f"--- {file_name} ---")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")
    return df

if __name__ == "__main__":
    df = load_excel("companies.xlsx", header=1)
    print(df.head())
