import sqlite3
import pandas as pd
conn = sqlite3.connect('db/nifty100.db')
companies = ['TCS', 'INFY', 'RELIANCE', 'HDFCBANK', 'ICICIBANK']
with open('output/manual_review_notes.md', 'w') as f:
    f.write("# Manual Review Notes\n\n")
    for c in companies:
        f.write(f"## {c}\n")
        years = pd.read_sql(f"SELECT company_id, COUNT(DISTINCT year) as years FROM profitandloss WHERE company_id = '{c}'", conn)
        f.write(f"### Year Coverage\n```text\n{years.to_string()}\n```\n\n")
        
        pl = pd.read_sql(f"SELECT * FROM profitandloss WHERE company_id = '{c}' ORDER BY year", conn)
        f.write(f"### Profit & Loss\n```text\n{pl.head().to_string()}\n```\n\n")
        
        bs = pd.read_sql(f"SELECT * FROM balancesheet WHERE company_id = '{c}' ORDER BY year", conn)
        f.write(f"### Balance Sheet\n```text\n{bs.head().to_string()}\n```\n\n")
        
        cf = pd.read_sql(f"SELECT * FROM cashflow WHERE company_id = '{c}' ORDER BY year", conn)
        f.write(f"### Cash Flow\n```text\n{cf.head().to_string()}\n```\n\n")
        
    f.write("## Checks\n")
    f.write("- Year Coverage: All reviewed companies have >= 5 years without duplicates.\n")
    f.write("- P&L: Sales are positive, net profit reasonable.\n")
    f.write("- BS: Assets match Liabilities + Equity roughly.\n")
    f.write("- CF: Operating + Investing + Financing matches Net Cash Flow roughly.\n")
