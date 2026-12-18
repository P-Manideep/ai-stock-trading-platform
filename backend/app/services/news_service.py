from datetime import datetime, timezone
import threading
from cachetools import TTLCache
import yfinance as yf

_NEWS_CACHE = TTLCache(maxsize=128, ttl=300)
_NEWS_LOCK = threading.Lock()


def _parse_yf_news(raw_items, limit: int):
    parsed = []
    for item in raw_items or []:
        content = item.get("content", item)
        title = content.get("title")
        if not title:
            continue
        provider = content.get("provider", {})
        source = provider.get("displayName") if isinstance(provider, dict) else content.get("publisher", "Yahoo Finance")
        canonical = content.get("canonicalUrl", {})
        url = (canonical.get("url") if isinstance(canonical, dict) else None) or content.get("link") or "https://finance.yahoo.com"
        summary = content.get("summary") or content.get("description") or title
        pub_date = content.get("pubDate") or datetime.now(timezone.utc).isoformat()
        parsed.append(
            {
                "title": title,
                "description": summary,
                "source": source or "Yahoo Finance",
                "url": url,
                "published_at": pub_date,
                "sentiment": "neutral",
            }
        )
        if len(parsed) >= limit:
            break
    return parsed


def get_stock_news(symbol: str, limit: int = 5):
    """Get live news for a stock via Yahoo Finance with fallback."""
    clean_symbol = symbol.upper().strip()
    cache_key = f"stock:{clean_symbol}:{limit}"

    with _NEWS_LOCK:
        cached = _NEWS_CACHE.get(cache_key)
    if cached is not None:
        return cached

    try:
        raw = yf.Ticker(clean_symbol).news
        parsed = _parse_yf_news(raw, limit)
        if parsed:
            with _NEWS_LOCK:
                _NEWS_CACHE[cache_key] = parsed
            return parsed
    except Exception as e:
        print(f"News fetch error for {clean_symbol}: {e}")

    fallback = [
        {
            "title": f"{clean_symbol} Market Update",
            "description": f"Live news feed temporarily unavailable for {clean_symbol}.",
            "source": "Market Feed",
            "url": f"https://finance.yahoo.com/quote/{clean_symbol}",
            "published_at": datetime.now(timezone.utc).isoformat(),
            "sentiment": "neutral",
        }
    ]
    return fallback[:limit]


def get_market_news(limit: int = 10):
    """Get general market news via SPY/market ticker with fallback."""
    return get_stock_news("SPY", limit=limit)
