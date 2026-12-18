from typing import List
from fastapi import APIRouter, Depends, HTTPException
from ..auth import get_verified_user
from ..models import User
from ..schemas import StockPrice
from ..services.news_service import get_market_news, get_stock_news
from ..services.stock_service import (
    EXCHANGES,
    SECTORS,
    get_multiple_stocks,
    get_stock_chart_history,
    get_stock_price,
    get_stocks_by_sector,
    get_top_gainers,
    get_top_losers,
    search_stocks,
)

router = APIRouter()


@router.get("/search")
def search_stocks_endpoint(q: str, current_user: User = Depends(get_verified_user)):
    results = search_stocks(q)
    return {"results": results}


@router.get("/price/{symbol}", response_model=StockPrice)
def get_stock_price_endpoint(symbol: str, current_user: User = Depends(get_verified_user)):
    data = get_stock_price(symbol)
    if not data:
        raise HTTPException(status_code=404, detail="Stock not found")
    return data


@router.get("/history/{symbol}")
def get_stock_history_endpoint(
    symbol: str,
    timeframe: str = "1M",
    current_user: User = Depends(get_verified_user),
):
    """Get historical OHLCV data for charting"""
    history = get_stock_chart_history(symbol, timeframe=timeframe)
    return {"symbol": symbol.upper(), "timeframe": timeframe, "history": history}


@router.post("/prices", response_model=List[StockPrice])
def get_multiple_prices(symbols: List[str], current_user: User = Depends(get_verified_user)):
    return get_multiple_stocks(symbols)


@router.get("/trending")
def get_trending_stocks(current_user: User = Depends(get_verified_user)):
    trending = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA", "JPM"]
    return {"stocks": get_multiple_stocks(trending)}


@router.get("/sectors")
def get_all_sectors(current_user: User = Depends(get_verified_user)):
    """Get all available sectors"""
    return {"sectors": SECTORS}


@router.get("/exchanges")
def get_all_exchanges(current_user: User = Depends(get_verified_user)):
    """Get all exchanges"""
    return {"exchanges": EXCHANGES}


@router.get("/sector/{sector}")
def get_sector_stocks(sector: str, current_user: User = Depends(get_verified_user)):
    """Get stocks by sector"""
    return {"stocks": get_stocks_by_sector(sector)}


@router.get("/gainers")
def get_top_gainers_route(current_user: User = Depends(get_verified_user)):
    """Get top gainers"""
    return {"stocks": get_top_gainers()}


@router.get("/losers")
def get_top_losers_route(current_user: User = Depends(get_verified_user)):
    """Get top losers"""
    return {"stocks": get_top_losers()}


@router.get("/market/news")
def get_market_news_route(current_user: User = Depends(get_verified_user)):
    """Get general market news"""
    return {"news": get_market_news()}


@router.get("/{symbol}/news")
def get_stock_news_route(symbol: str, current_user: User = Depends(get_verified_user)):
    """Get news for a stock"""
    return {"news": get_stock_news(symbol)}