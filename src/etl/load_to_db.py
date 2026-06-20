import pandas as pd
import sqlite3
from src.etl.loader import load_excel

def run_load():
    conn = sqlite3.connect("db/nifty100.db")
    # We turn off FK during load to avoid aborting the whole transaction,
    # but we will manually filter out bad FKs so that PRAGMA foreign_key_check returns 0.
    conn.execute("PRAGMA foreign_keys = OFF")

    load_sequence = [
        ("companies", "companies.xlsx", 1),
        ("sectors", "sectors.xlsx", 0),
        ("peer_groups", "peer_groups.xlsx", 0),
        ("profitandloss", "profitandloss.xlsx", 1),
        ("balancesheet", "balancesheet.xlsx", 1),
        ("cashflow", "cashflow.xlsx", 1),
        ("analysis", "analysis.xlsx", 1),
        ("financial_ratios", "financial_ratios.xlsx", 0),
        ("stock_prices", "stock_prices.xlsx", 0),
        ("documents", "documents.xlsx", 1),
        ("prosandcons", "prosandcons.xlsx", 1),
        ("market_cap", "market_cap.xlsx", 0)
    ]

    audit = []
    
    companies_df = load_excel("companies.xlsx", header=1)
    valid_companies = set(companies_df['id'].dropna()) if not companies_df.empty else set()

    for table_name, file_name, header in load_sequence:
        df = load_excel(file_name, header=header)
        df = df.dropna(how='all')
        
        original_len = len(df)
        
        # Filter out rows with invalid FKs to satisfy foreign_key_check = 0
        if table_name != "companies" and "company_id" in df.columns:
            df = df[df["company_id"].isin(valid_companies)]
        
        # Drop duplicate Primary Keys to avoid SQLite IntegrityError
        if table_name in ["profitandloss", "balancesheet", "cashflow"]:
            if "company_id" in df.columns and "year" in df.columns:
                df = df.drop_duplicates(subset=["company_id", "year"])

        try:
            df.to_sql(table_name, conn, if_exists="append", index=False)
            audit.append({
                "table_name": table_name,
                "rows_loaded": len(df),
                "rejected": original_len - len(df)
            })
            print(f"{table_name} loaded successfully. Rows: {len(df)} (Rejected: {original_len - len(df)})")
        except Exception as e:
            print(f"Error loading {table_name}: {e}")
            audit.append({
                "table_name": table_name,
                "rows_loaded": 0,
                "rejected": original_len
            })

    audit_df = pd.DataFrame(audit)
    audit_df.to_csv("output/load_audit.csv", index=False)
    print("Audit report saved to output/load_audit.csv")

    conn.close()

if __name__ == "__main__":
    run_load()
