from src.etl.normaliser import normalize_year, normalize_ticker
import pytest

class TestNormalizeYear:
    @pytest.mark.parametrize("input_val, expected", [
        (2024, 2024),
        (2024.0, 2024),
        ("2024-25", 2024),
        ("FY2023", 2023),
        ("Mar 2021", 2021),
        ("Dec 2012", 2012),
        ("2023 15", 2023),
    ])
    def test_valid_years(self, input_val, expected):
        assert normalize_year(input_val) == expected

    @pytest.mark.parametrize("input_val", [
        "TTM",
        "invalid",
        None,
        "",
        "  ",
    ])
    def test_invalid_years(self, input_val):
        assert normalize_year(input_val) is None

class TestNormaliseTicker:
    def test_ticker_upper(self):
        assert normalize_ticker("tcs") == "TCS"

    def test_ticker_ns(self):
        assert normalize_ticker("tcs.ns") == "TCS"

    def test_ticker_bo(self):
        assert normalize_ticker("reliance.bo") == "RELIANCE"

    @pytest.mark.parametrize("input_val, expected", [
        ("ABB", "ABB"),
        (" abb ", "ABB"),
        ("ABB.NS", "ABB"),
        ("ADANI ENSOL", "ADANIENSOL"),
        ("HDFC_BANK", "HDFC_BANK"),
        ("123TICKER", "123TICKER"),
        ("TICKER-123", "TICKER-123"),
        ("reliance", "RELIANCE"),
        ("ReLiAnCe ", "RELIANCE"),
        ("TCS.BO", "TCS"),
        ("INFY EQ", "INFYEQ"),
        ("M&M", "M&M"),
        ("BAJAJ-AUTO", "BAJAJ-AUTO"),
        ("TATAMOTORS", "TATAMOTORS"),
        ("L&T", "L&T"),
        ("ONGC ", "ONGC"),
        (" ITC ", "ITC"),
        ("HINDUNILVR", "HINDUNILVR"),
        ("SBIN", "SBIN"),
        ("ICICIBANK", "ICICIBANK"),
        ("", ""),
        ("   ", ""),
        ("-", "-"),
        ("&", "&"),
        (".", "."),
    ])
    def test_valid_tickers(self, input_val, expected):
        assert normalize_ticker(input_val) == expected

    def test_none_ticker(self):
        assert normalize_ticker(None) is None
