import pandas as pd
from pathlib import Path
from src.etl.loader import load_excel

def run_validations():
    failures = []
    
    # Load required dataframes
    companies = load_excel("companies.xlsx", header=1)
    pl = load_excel("profitandloss.xlsx", header=1)
    bs = load_excel("balancesheet.xlsx", header=1)
    cf = load_excel("cashflow.xlsx", header=1)
    sectors = load_excel("sectors.xlsx", header=0)
    stock_prices = load_excel("stock_prices.xlsx", header=0)

    # Clean data (dropna on critical columns for some rules to avoid errors)
    if not pl.empty:
        pl_clean = pl.dropna(subset=['company_id', 'year'])
    if not bs.empty:
        bs_clean = bs.dropna(subset=['company_id', 'year'])
    if not cf.empty:
        cf_clean = cf.dropna(subset=['company_id', 'year'])

    # DQ-01: PK Uniqueness (companies.id)
    if not companies.empty:
        duplicates = companies[companies["id"].duplicated(keep=False)]
        for _, row in duplicates.iterrows():
            failures.append({
                "rule_id": "DQ-01", "severity": "CRITICAL", "table": "companies",
                "record": row["id"], "message": "Duplicate company_id"
            })

    # DQ-02: Composite Key (profitandloss company_id + year)
    if not pl.empty:
        duplicates = pl_clean[pl_clean.duplicated(subset=["company_id", "year"], keep=False)]
        for _, row in duplicates.iterrows():
            failures.append({
                "rule_id": "DQ-02", "severity": "CRITICAL", "table": "profitandloss",
                "record": f"{row['company_id']}-{row['year']}", "message": "Duplicate company-year"
            })

    # DQ-03: FK Integrity (profitandloss against companies)
    if not pl.empty and not companies.empty:
        valid_ids = set(companies["id"].dropna())
        bad_rows = pl_clean[~pl_clean["company_id"].isin(valid_ids)]
        for _, row in bad_rows.iterrows():
            failures.append({
                "rule_id": "DQ-03", "severity": "CRITICAL", "table": "profitandloss",
                "record": row["company_id"], "message": "FK missing in companies"
            })

    # DQ-04: Balance Sheet Check (Assets = Liabilities + Equity)
    if not bs.empty:
        for _, row in bs_clean.iterrows():
            assets = row.get("total_assets", 0)
            # Standard: Equity (Capital + Reserves) + Liabilities
            rhs = row.get("total_liabilities", 0) + row.get("equity_capital", 0) + row.get("reserves", 0)
            if pd.isna(assets) or pd.isna(rhs): continue
            diff = abs(assets - rhs)
            if assets > 0 and (diff / assets > 0.01):
                failures.append({
                    "rule_id": "DQ-04", "severity": "WARNING", "table": "balancesheet",
                    "record": f"{row['company_id']}-{row['year']}", "message": "Balance mismatch"
                })

    # DQ-05: OPM Cross Check
    if not pl.empty:
        for _, row in pl_clean.iterrows():
            sales = row.get("sales", 0)
            op_profit = row.get("operating_profit", 0)
            opm_pct = row.get("opm_percentage", 0)
            if pd.isna(sales) or pd.isna(op_profit) or pd.isna(opm_pct): continue
            if sales > 0:
                calc_opm = (op_profit / sales) * 100
                if abs(calc_opm - opm_pct) > 5: # 5% tolerance
                    failures.append({
                        "rule_id": "DQ-05", "severity": "WARNING", "table": "profitandloss",
                        "record": f"{row['company_id']}-{row['year']}", "message": "OPM mismatch"
                    })

    # DQ-06: Positive Sales
    if not pl.empty:
        for _, row in pl_clean.iterrows():
            if row.get("sales", 0) < 0:
                failures.append({
                    "rule_id": "DQ-06", "severity": "WARNING", "table": "profitandloss",
                    "record": f"{row['company_id']}-{row['year']}", "message": "Negative sales"
                })

    # DQ-07: Net Cash
    if not cf.empty:
        for _, row in cf_clean.iterrows():
            calc_net = row.get('operating_activity', 0) + row.get('investing_activity', 0) + row.get('financing_activity', 0)
            actual_net = row.get('net_cash_flow', 0)
            if pd.notna(calc_net) and pd.notna(actual_net):
                if abs(calc_net - actual_net) > 5: # Tolerance
                    failures.append({
                        "rule_id": "DQ-07", "severity": "WARNING", "table": "cashflow",
                        "record": f"{row['company_id']}-{row['year']}", "message": "Net cash mismatch"
                    })

    # DQ-08: Tax Rate
    if not pl.empty:
        for _, row in pl_clean.iterrows():
            tax = row.get("tax_percentage", 0)
            if pd.notna(tax) and (tax < 0 or tax > 50):
                failures.append({
                    "rule_id": "DQ-08", "severity": "WARNING", "table": "profitandloss",
                    "record": f"{row['company_id']}-{row['year']}", "message": "Tax rate out of bounds (0-50)"
                })

    # DQ-09: Dividend Cap
    if not pl.empty:
        for _, row in pl_clean.iterrows():
            div = row.get("dividend_payout", 0)
            if pd.notna(div) and div > 100:
                failures.append({
                    "rule_id": "DQ-09", "severity": "WARNING", "table": "profitandloss",
                    "record": f"{row['company_id']}-{row['year']}", "message": "Dividend payout > 100%"
                })

    # DQ-10: URL Validation
    if not companies.empty:
        for _, row in companies.iterrows():
            url = str(row.get("website", ""))
            if url and not url.startswith("http") and url != "nan":
                failures.append({
                    "rule_id": "DQ-10", "severity": "WARNING", "table": "companies",
                    "record": row["id"], "message": "Invalid URL"
                })

    # DQ-11: EPS Sign
    if not pl.empty:
        for _, row in pl_clean.iterrows():
            profit = row.get("net_profit", 0)
            eps = row.get("eps", 0)
            if pd.notna(profit) and pd.notna(eps):
                if (profit > 0 and eps < 0) or (profit < 0 and eps > 0):
                    failures.append({
                        "rule_id": "DQ-11", "severity": "WARNING", "table": "profitandloss",
                        "record": f"{row['company_id']}-{row['year']}", "message": "EPS sign mismatch"
                    })

    # DQ-12: Year Range
    if not pl.empty:
        for _, row in pl_clean.iterrows():
            year = row.get("year")
            if pd.notna(year) and (year < 2010 or year > 2025):
                failures.append({
                    "rule_id": "DQ-12", "severity": "WARNING", "table": "profitandloss",
                    "record": f"{row['company_id']}-{row['year']}", "message": "Year out of bounds (2010-2025)"
                })

    # DQ-13: Duplicate Ticker
    if not companies.empty:
        duplicates = companies[companies["id"].duplicated(keep=False)]
        for _, row in duplicates.iterrows():
            failures.append({
                "rule_id": "DQ-13", "severity": "CRITICAL", "table": "companies",
                "record": row["id"], "message": "Duplicate ticker"
            })

    # DQ-14: Positive Stock Price
    if not stock_prices.empty:
        for _, row in stock_prices.iterrows():
            if row.get("close_price", 0) <= 0:
                failures.append({
                    "rule_id": "DQ-14", "severity": "WARNING", "table": "stock_prices",
                    "record": row.get("company_id", "unknown"), "message": "Non-positive stock price"
                })

    # DQ-15: Sector Exists
    if not sectors.empty:
        for _, row in sectors.iterrows():
            if pd.isna(row.get("broad_sector")):
                failures.append({
                    "rule_id": "DQ-15", "severity": "WARNING", "table": "sectors",
                    "record": row.get("company_id", "unknown"), "message": "Missing sector"
                })

    # DQ-16: Minimum Coverage
    if not pl.empty:
        coverage = pl_clean.groupby("company_id")["year"].nunique()
        bad_coverage = coverage[coverage < 5]
        for comp_id, _ in bad_coverage.items():
            failures.append({
                "rule_id": "DQ-16", "severity": "WARNING", "table": "profitandloss",
                "record": comp_id, "message": "Coverage < 5 years"
            })

    # Export failures
    out_path = Path("C:/Users/Dell/OneDrive/personal/my codes/bluestock_internship/nifty100_project/output/validation_failures.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(failures).to_csv(out_path, index=False)
    print(f"Validation completed. {len(failures)} failures written to {out_path}")

if __name__ == "__main__":
    run_validations()
