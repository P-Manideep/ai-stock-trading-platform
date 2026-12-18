from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List
import hashlib
import threading
from cachetools import TTLCache
import yfinance as yf

# In-memory TTL caches to avoid hammering Yahoo Finance on every request
_PRICE_CACHE = TTLCache(maxsize=256, ttl=60)
_HISTORY_CACHE = TTLCache(maxsize=128, ttl=300)
_CACHE_LOCK = threading.Lock()

STOCK_DATABASE = {
    "AAPL": {"name": "Apple Inc.", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "GOOGL": {"name": "Alphabet Inc.", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "MSFT": {"name": "Microsoft Corp", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "AMZN": {"name": "Amazon.com Inc.", "sector": "Consumer Cyclical", "exchange": "NASDAQ", "country": "US"},
    "TSLA": {"name": "Tesla Inc.", "sector": "Automotive", "exchange": "NASDAQ", "country": "US"},
    "META": {"name": "Meta Platforms", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "NVDA": {"name": "NVIDIA Corp", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "NFLX": {"name": "Netflix Inc.", "sector": "Entertainment", "exchange": "NASDAQ", "country": "US"},
    "AMD": {"name": "Advanced Micro Devices", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "INTC": {"name": "Intel Corp", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "CRM": {"name": "Salesforce", "sector": "Technology", "exchange": "NYSE", "country": "US"},
    "ORCL": {"name": "Oracle Corp", "sector": "Technology", "exchange": "NYSE", "country": "US"},
    "ADBE": {"name": "Adobe Inc.", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "CSCO": {"name": "Cisco Systems", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "AVGO": {"name": "Broadcom Inc.", "sector": "Technology", "exchange": "NASDAQ", "country": "US"},
    "JPM": {"name": "JPMorgan Chase", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "BAC": {"name": "Bank of America", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "WFC": {"name": "Wells Fargo", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "GS": {"name": "Goldman Sachs", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "MS": {"name": "Morgan Stanley", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "V": {"name": "Visa Inc.", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "MA": {"name": "Mastercard Inc.", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "PYPL": {"name": "PayPal Holdings", "sector": "Financial", "exchange": "NASDAQ", "country": "US"},
    "XYZ": {"name": "Block Inc.", "sector": "Financial", "exchange": "NYSE", "country": "US"},
    "COIN": {"name": "Coinbase Global", "sector": "Financial", "exchange": "NASDAQ", "country": "US"},
    "WMT": {"name": "Walmart Inc.", "sector": "Retail", "exchange": "NYSE", "country": "US"},
    "HD": {"name": "Home Depot", "sector": "Retail", "exchange": "NYSE", "country": "US"},
    "MCD": {"name": "McDonald's", "sector": "Consumer Cyclical", "exchange": "NYSE", "country": "US"},
    "NKE": {"name": "Nike Inc.", "sector": "Consumer Cyclical", "exchange": "NYSE", "country": "US"},
    "SBUX": {"name": "Starbucks", "sector": "Consumer Cyclical", "exchange": "NASDAQ", "country": "US"},
    "TGT": {"name": "Target Corp", "sector": "Retail", "exchange": "NYSE", "country": "US"},
    "COST": {"name": "Costco Wholesale", "sector": "Retail", "exchange": "NASDAQ", "country": "US"},
}

SECTORS = ["Technology", "Financial", "Healthcare", "Energy", "Consumer Goods", "Industrial", "Retail", "Automotive"]
EXCHANGES = ["NASDAQ", "NYSE", "NSE", "BSE"]

TIMEFRAME_TO_PERIOD = {
    "1D": ("5d", "1h"),
    "1W": ("5d", "1d"),
    "1M": ("1mo", "1d"),
    "3M": ("3mo", "1d"),
    "1Y": ("1y", "1d"),
}


def _fallback_price(symbol: str):
    """Deterministic fallback only if Yahoo Finance is unreachable."""
    base_prices = {
        "AAPL": 178.50, "GOOGL": 142.30, "MSFT": 378.90, "AMZN": 155.20,
        "TSLA": 242.80, "META": 485.60, "NVDA": 722.40, "NFLX": 485.30,
    }
    h = int(hashlib.md5(symbol.encode()).hexdigest()[:8], 16)
    base = base_prices.get(symbol, 50.0 + (h % 450))
    change = round(((h % 1000) / 100.0) - 5.0, 2)
    price = round(base + change, 2)
    return {
        "symbol": symbol,
        "name": STOCK_DATABASE.get(symbol, {}).get("name", symbol),
        "sector": STOCK_DATABASE.get(symbol, {}).get("sector", "Unknown"),
        "exchange": STOCK_DATABASE.get(symbol, {}).get("exchange", "Unknown"),
        "price": price,
        "open": round(base, 2),
        "high": round(max(price, base) * 1.01, 2),
        "low": round(min(price, base) * 0.99, 2),
        "change": change,
        "change_percent": round((change / base) * 100, 2) if base else 0.0,
        "volume": 1000000 + (h % 20000000),
        "timestamp": datetime.utcnow(),
    }


def get_stock_price(symbol: str):
    """Get real-time stock price with 60s TTL caching."""
    symbol = symbol.upper().strip()

    with _CACHE_LOCK:
        cached = _PRICE_CACHE.get(symbol)
    if cached is not None:
        return cached

    meta = STOCK_DATABASE.get(symbol, {})
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period="5d")
        if hist is not None and len(hist) >= 1:
            latest = hist.iloc[-1]
            current = float(latest["Close"])
            prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else float(latest["Open"])
            change = current - prev
            change_pct = (change / prev * 100) if prev else 0.0
            volume = int(latest["Volume"]) if "Volume" in hist.columns and latest["Volume"] == latest["Volume"] else 0

            result = {
                "symbol": symbol,
                "name": meta.get("name", symbol),
                "sector": meta.get("sector", "Unknown"),
                "exchange": meta.get("exchange", "Unknown"),
                "price": round(current, 2),
                "open": round(float(latest["Open"]), 2),
                "high": round(float(latest["High"]), 2),
                "low": round(float(latest["Low"]), 2),
                "change": round(change, 2),
                "change_percent": round(change_pct, 2),
                "volume": volume,
                "timestamp": datetime.utcnow(),
            }
            with _CACHE_LOCK:
                _PRICE_CACHE[symbol] = result
            return result
    except Exception as e:
        print(f"Failed to fetch live price for {symbol}: {e}")

    fallback = _fallback_price(symbol)
    with _CACHE_LOCK:
        _PRICE_CACHE[symbol] = fallback
    return fallback


def get_stock_history(symbol: str, period: str = "3mo", interval: str = "1d"):
    """Get historical DataFrame with 5-minute TTL caching."""
    symbol = symbol.upper().strip()
    cache_key = f"{symbol}:{period}:{interval}"

    with _CACHE_LOCK:
        cached = _HISTORY_CACHE.get(cache_key)
    if cached is not None:
        return cached

    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period=period, interval=interval)
        if hist is not None and len(hist) > 0:
            with _CACHE_LOCK:
                _HISTORY_CACHE[cache_key] = hist
            return hist
    except Exception as e:
        print(f"History fetch error for {symbol}: {e}")

    return None


def get_stock_chart_history(symbol: str, timeframe: str = "1M"):
    """Return chart-ready historical points for the frontend."""
    period, interval = TIMEFRAME_TO_PERIOD.get(timeframe.upper(), ("1mo", "1d"))
    hist = get_stock_history(symbol, period=period, interval=interval)
    if hist is None or len(hist) == 0:
        return []

    points = []
    date_fmt = "%b %d %H:%M" if interval == "1h" else "%b %d"
    for idx, row in hist.iterrows():
        vol = int(row["Volume"]) if "Volume" in hist.columns and row["Volume"] == row["Volume"] else 0
        points.append(
            {
                "date": idx.strftime(date_fmt),
                "price": round(float(row["Close"]), 2),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "volume": vol,
            }
        )
    return points


def search_stocks(query: str, sector: str = None, exchange: str = None):
    """Search stocks with filters."""
    query = query.lower().strip()
    results = []

    for sym, data in STOCK_DATABASE.items():
        if sector and data.get("sector") != sector:
            continue
        if exchange and data.get("exchange") != exchange:
            continue

        if query in sym.lower() or query in data["name"].lower():
            results.append(
                {
                    "symbol": sym,
                    "name": data["name"],
                    "sector": data.get("sector", "Unknown"),
                    "exchange": data.get("exchange", "Unknown"),
                    "country": data.get("country", "Unknown"),
                }
            )
            if len(results) >= 20:
                break

    return results


def get_multiple_stocks(symbols: List[str]):
    """Fetch multiple stocks concurrently using a bounded thread pool."""
    if not symbols:
        return []
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(get_stock_price, symbols))
    return [r for r in results if r]


def get_trending_stocks():
    trending = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "META", "NVDA", "NFLX"]
    return get_multiple_stocks(trending)


def get_stocks_by_sector(sector: str):
    stocks = [sym for sym, data in STOCK_DATABASE.items() if data.get("sector") == sector]
    return get_multiple_stocks(stocks[:10])


def get_top_gainers():
    all_stocks = list(STOCK_DATABASE.keys())[:16]
    stock_data = get_multiple_stocks(all_stocks)
    return sorted(stock_data, key=lambda x: x["change_percent"], reverse=True)[:10]


def get_top_losers():
    all_stocks = list(STOCK_DATABASE.keys())[:16]
    stock_data = get_multiple_stocks(all_stocks)
    return sorted(stock_data, key=lambda x: x["change_percent"])[:10]


def validate_symbol(symbol: str) -> bool:
    return symbol.upper() in STOCK_DATABASE