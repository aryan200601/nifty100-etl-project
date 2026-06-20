-- Query 1: Top Revenue Companies
SELECT
    c.company_name,
    MAX(p.sales) AS sales
FROM profitandloss p
JOIN companies c ON c.id = p.company_id
GROUP BY c.company_name
ORDER BY sales DESC
LIMIT 10;

-- Query 2: Highest Profit Companies
SELECT
    c.company_name,
    MAX(p.net_profit) AS highest_profit
FROM profitandloss p
JOIN companies c ON c.id = p.company_id
GROUP BY c.company_name
ORDER BY highest_profit DESC
LIMIT 10;

-- Query 3: Sector-wise Company Count
SELECT
    s.broad_sector,
    COUNT(*) AS company_count
FROM companies c
JOIN sectors s ON c.id = s.company_id
GROUP BY s.broad_sector
ORDER BY company_count DESC;

-- Query 4: Average OPM
SELECT
    company_id,
    AVG(opm_percentage) AS avg_opm
FROM profitandloss
GROUP BY company_id
ORDER BY avg_opm DESC
LIMIT 10;

-- Query 5: Top Market Cap
SELECT
    company_id,
    market_cap_crore
FROM market_cap
ORDER BY market_cap_crore DESC
LIMIT 10;

-- Query 6: Lowest P/E Ratio (Value Stocks)
SELECT
    c.company_name,
    m.pe_ratio
FROM market_cap m
JOIN companies c ON c.id = m.company_id
WHERE m.pe_ratio > 0
ORDER BY m.pe_ratio ASC
LIMIT 10;

-- Query 7: Highest Dividend Yield Companies
SELECT
    c.company_name,
    m.dividend_yield_pct
FROM market_cap m
JOIN companies c ON c.id = m.company_id
ORDER BY m.dividend_yield_pct DESC
LIMIT 10;

-- Query 8: Best Compounded Profit Growth
SELECT
    c.company_name,
    a.compounded_profit_growth
FROM analysis a
JOIN companies c ON c.id = a.company_id
ORDER BY CAST(REPLACE(a.compounded_profit_growth, '%', '') AS REAL) DESC
LIMIT 10;

-- Query 9: Highest ROE Percentage
SELECT
    company_name,
    roe_percentage
FROM companies
ORDER BY roe_percentage DESC
LIMIT 10;

-- Query 10: Cash Rich Companies (Highest Free Cash Flow)
SELECT
    c.company_name,
    f.free_cash_flow_cr
FROM financial_ratios f
JOIN companies c ON c.id = f.company_id
ORDER BY f.free_cash_flow_cr DESC
LIMIT 10;
