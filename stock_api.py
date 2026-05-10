import yfinance as yf  # Yahoo Finance wrapper used to fetch stock data and company metadata

VALID_PERIODS = ("7d", "1mo", "3mo", "6mo", "1y", "5y")  # allowed history ranges for the app


class StockDataError(Exception):
    pass  # custom exception type for stock-data fetch and validation errors


def normalize_symbol(symbol):
    if symbol is None:
        return ""  # treat None as empty input
    return symbol.strip().upper()  # remove whitespace and normalize symbol case


def fetch_stock_data(symbol, period="1mo"):
    symbol = normalize_symbol(symbol)  # normalize user input immediately
    if not symbol:
        raise StockDataError("Please enter a stock symbol.")  # require a non-empty symbol
    if period not in VALID_PERIODS:
        raise StockDataError(f"Unsupported period: {period}.")  # validate the selected period

    try:
        ticker = yf.Ticker(symbol)  # create yfinance ticker object for the symbol
        history = ticker.history(period=period, auto_adjust=False)  # download price history
    except Exception as exc:
        raise StockDataError(
            f"Could not fetch data for '{symbol}'. Network or API error: {exc}"
        ) from None  # convert any lower-level error into app-friendly exception

    if history is None or history.empty:
        raise StockDataError(
            f"No data found for symbol '{symbol}'. Please check the symbol and try again."
        )  # handle invalid symbols or empty API results

    info = {}  # prepare metadata dictionary
    try:
        raw_info = ticker.info or {}  # attempt to g   et company info from ticker
        info = {
            "symbol": symbol,
            "name": raw_info.get("longName") or raw_info.get("shortName") or symbol,
            "currency": raw_info.get("currency", ""),
            "exchange": raw_info.get("fullExchangeName") or raw_info.get("exchange", ""),
            "sector": raw_info.get("sector", ""),
        }  # map info fields with fallbacks
    except Exception:
        info = {"symbol": symbol, "name": symbol, "currency": "", "exchange": "", "sector": ""}
        # if ticker.info fails, use safe defaults

    return history, info  # return the raw history DataFrame and metadata dictionary
