import re
import pandas as pd
import numpy as np

def normalize_year(year):
    if pd.isna(year) or year is None:
        return None
    year = str(year).strip()
    match = re.search(r"\d{4}", year)
    if match:
        return int(match.group())
    return None

def normalize_ticker(ticker):
    if pd.isna(ticker) or ticker is None:
        return None
    ticker = str(ticker).upper().strip()
    ticker = ticker.replace(".NS", "")
    ticker = ticker.replace(".BO", "")
    ticker = ticker.replace(" ", "")
    return ticker
