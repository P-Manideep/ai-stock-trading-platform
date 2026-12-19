# 🚀 AI-Powered Stock Trading Platform

> A full-stack paper trading simulator with live Yahoo Finance market data, multi-timeframe charts, technical-analysis trading signals, and portfolio analytics

<p>
  <a href="https://ai-stock-trading-platform-ruby.vercel.app"><img src="https://img.shields.io/badge/Live%20Demo-Vercel-000000?logo=vercel" alt="Live Demo" /></a>
  <a href="https://ai-stock-trading-api.onrender.com/docs"><img src="https://img.shields.io/badge/API%20Docs-Swagger-85EA2D?logo=swagger&logoColor=black" alt="API Docs" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11-blue.svg" alt="Python" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-0.104-green.svg" alt="FastAPI" /></a>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/React-18-61DAFB.svg" alt="React" /></a>
</p>

🔗 **Live App:** [ai-stock-trading-platform-ruby.vercel.app](https://ai-stock-trading-platform-ruby.vercel.app)  
📖 **Live Swagger API Docs:** [ai-stock-trading-api.onrender.com/docs](https://ai-stock-trading-api.onrender.com/docs)  
*Note: The backend runs on Render's free tier, so the first request after inactivity may take 30–50 seconds to wake up.*

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [API Documentation](#-api-documentation)
- [Prediction & Signal Engine](#-prediction--signal-engine)
- [Project Structure](#-project-structure)
- [Roadmap](#-roadmap)
- [Author](#-author)

---

## 🎯 Overview

A full-stack paper trading simulator combining live market data, technical-indicator predictions, and cloud-hosted PostgreSQL persistence. Users start with **$10,000** in virtual cash to research US equities, execute simulated trades, track portfolio risk metrics, and manage watchlists and price alerts.

### Highlights

- **Live Market Integration**: Real-time quotes, OHLCV historical charts, and news headlines via Yahoo Finance (`yfinance`).
- **Performance Optimized**: In-memory TTL caching (`cachetools`, 60s quotes / 5m history & news), concurrent batch fetching (`ThreadPoolExecutor`), and React lazy loading.
- **Technical Analysis Engine**: Automated RSI, MACD, Bollinger Bands, and Moving Average signals with 1-hour database caching.
- **Production Deployed**: Frontend on **Vercel**, FastAPI backend on **Render** (`render.yaml` Blueprint), and PostgreSQL on **Neon**.

---

## ✨ Key Features

### 🔐 Authentication & Security
- JWT bearer authentication (`HS256`) with automatic 401 session-expiry handling
- Password hashing with `bcrypt`
- Role-based access control (`is_admin` guard on all `/admin/*` endpoints)
- Editable user profile (`GET/PUT /auth/me`) and environment-scoped CORS

### 📊 Portfolio Management
- Real-time portfolio valuation, per-holding P/L, and transaction history
- Buy/Sell order simulation with positive-quantity and balance validation
- Portfolio analytics: average return, volatility, Sharpe ratio, and best/worst performers

### 📈 Stock Market Features
- **32 Major US Equities** across NASDAQ and NYSE with instant search
- Live quotes, OHLC stats, and interactive Recharts area charts (`1D`, `1W`, `1M`, `3M`, `1Y`)
- Market movers: Trending stocks, Top Gainers, and Top Losers

### 🤖 Prediction & Signal Engine
- Technical indicators: RSI (14), MACD (12, 26, 9), Bollinger Bands (20, 2σ), and 7/21/50-day Moving Averages
- Buy / Sell / Hold signals with confidence scores and 7-day price projections

### ⭐ Additional Features
- Personal watchlist and `above` / `below` price alerts
- Live stock and market news via Yahoo Finance
- Admin monitoring endpoints for platform stats, users, and transactions

---

## 🛠 Tech Stack

### Backend
- **FastAPI** — Async REST API framework with automatic OpenAPI/Swagger docs
- **Python 3.11** — Core backend runtime
- **SQLAlchemy 2.0 + Pydantic v2** — ORM & request/response validation
- **PostgreSQL (Neon)** — Production database (with SQLite fallback for local dev)
- **yfinance, pandas, NumPy, cachetools** — Live market data, technical indicators, and TTL caching
- **python-jose & passlib/bcrypt** — JWT authentication and password hashing

### Frontend
- **React 18 + Vite** — Modern SPA with code splitting
- **Tailwind CSS** — Dark-mode utility-first styling
- **Recharts** — Interactive responsive price charts
- **Axios** — HTTP client with JWT and 401 interceptors
- **Framer Motion & Lucide React** — Animations and icons

---

## 🏗 Architecture

```text
React + Vite SPA (Vercel)
        ↓  HTTPS / REST (JWT Bearer)
FastAPI Backend (Render)
        ↓
Route Layer → Service Layer (TTL Cache + ThreadPool) → SQLAlchemy ORM
                                                             ↓
                                               PostgreSQL (Neon) / SQLite (Local)
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 20.19+ (or 22.12+)
- Git

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload
```
- **Local API:** `http://localhost:8000`
- **Swagger Docs:** `http://localhost:8000/docs`
- *(Uses local SQLite `trading.db` automatically when `DATABASE_URL` is not set.)*

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
- **Local Frontend:** `http://localhost:5173`

---

## ⚙️ Environment Variables

### Backend (`backend/.env`)
| Variable | Description |
| :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string (defaults to local SQLite if omitted) |
| `SECRET_KEY` | Random secret key for signing JWTs |
| `ALLOWED_ORIGINS` | Comma-separated allowed frontend URLs (e.g. `http://localhost:5173,https://your-app.vercel.app`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiration in minutes (default: `60`) |

### Frontend (`frontend/.env`)
| Variable | Description |
| :--- | :--- |
| `VITE_API_URL` | Base URL of the FastAPI backend (no trailing slash) |

---

## 📚 API Documentation

```text
Authentication & Profile
POST   /auth/register                 - Register a new user
POST   /auth/login                    - Login and receive JWT token
GET    /auth/me                       - Get current user profile
PUT    /auth/me                       - Update email or mobile

Stocks & News
GET    /stocks/search?q=              - Search stocks by symbol or name
GET    /stocks/price/{symbol}         - Live quote & OHLC stats
GET    /stocks/history/{symbol}       - Historical OHLCV (?timeframe=1D|1W|1M|3M|1Y)
GET    /stocks/trending               - Trending stocks
GET    /stocks/gainers                - Top gainers
GET    /stocks/losers                 - Top losers
GET    /stocks/market/news            - General market news
GET    /stocks/{symbol}/news          - Symbol-specific news

Portfolio
GET    /portfolio/                    - Current holdings with P/L
GET    /portfolio/value               - Cash, stocks, and total asset value
POST   /portfolio/buy                 - Buy shares (quantity > 0)
POST   /portfolio/sell                - Sell shares (quantity > 0)
GET    /portfolio/transactions        - Transaction history
GET    /portfolio/analytics           - Volatility, Sharpe ratio, best/worst return

Predictions
GET    /predictions/{symbol}          - 7-day forecast, trend, indicators & signal

Watchlist & Price Alerts
GET    /watchlist/                    - Get watchlist with live prices
POST   /watchlist/add?symbol=         - Add stock to watchlist
DELETE /watchlist/{id}                - Remove stock from watchlist
GET    /watchlist/alerts              - List active price alerts
POST   /watchlist/alerts              - Create price alert (above/below)
DELETE /watchlist/alerts/{id}         - Delete price alert

Admin (Admin Role Required)
GET    /admin/stats                   - Platform statistics
GET    /admin/users                   - All registered users
GET    /admin/transactions            - Platform-wide transactions
GET    /admin/popular-stocks          - Most traded symbols
DELETE /admin/user/{user_id}          - Delete a user account
```

---

## 🤖 Prediction & Signal Engine

### Technical Indicators
- **RSI (14-period)** — Momentum / overbought & oversold detection
- **MACD (12, 26, 9)** — Trend & histogram momentum
- **Bollinger Bands (20-period, 2σ)** — Volatility range
- **Moving Averages (7 / 21 / 50-day)** — Short- and medium-term trend multiplier

### Signal Scoring
```text
Score Calculation:
- RSI < 30:         +2 (Oversold)     |  RSI > 70:        -2 (Overbought)
- RSI < 40:         +1 (Low)          |  RSI > 60:        -1 (High)
- MACD Hist > 0:    +1 (Bullish)      |  MACD Hist <= 0:  -1 (Bearish)
- Price < BB Lower: +1 (Oversold)     |  Price > BB Upper:-1 (Overbought)

Signal Output:
- Score >= 3:  STRONG BUY  (90%)
- Score >= 1:  BUY         (75%)
- Score <= -3: STRONG SELL (90%)
- Score <= -1: SELL        (75%)
- Else:        HOLD        (60%)
```

> ⚠️ *Disclaimer: Built for educational and portfolio purposes only—predictions and signals are not financial advice.*

---

## 📁 Project Structure

```text
ai-stock-trading-platform/
├── render.yaml                      # Render Blueprint config
├── backend/
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── main.py                  # FastAPI app & CORS
│       ├── database.py              # PostgreSQL / SQLite engine
│       ├── models.py                # SQLAlchemy ORM models
│       ├── schemas.py               # Pydantic v2 schemas
│       ├── auth.py                  # JWT, bcrypt & admin guards
│       ├── routes/                  # API route modules
│       └── services/                # Market data, indicators & news
└── frontend/
    ├── vercel.json                  # Vercel SPA rewrite rules
    ├── .env.example
    └── src/
        ├── App.jsx                  # Router & auth state
        ├── services/api.js          # Axios client + interceptors
        └── components/              # Dashboard, StockChart, TradingPanel, etc.
```

---

## 🗺 Roadmap

### ✅ Completed
- [x] JWT authentication, bcrypt hashing & admin RBAC
- [x] Live Yahoo Finance quotes, OHLCV charts & news
- [x] Paper trading, portfolio analytics & transaction history
- [x] Technical-indicator prediction engine with DB caching
- [x] Watchlist & price alert endpoints
- [x] Cloud deployment (Vercel + Render + Neon PostgreSQL)

### 📅 Planned
- [ ] Indian market (NSE/BSE) stock coverage
- [ ] WebSocket live price streaming
- [ ] Docker & CI/CD pipeline (GitHub Actions)
- [ ] Admin dashboard UI & alert trigger notifications

---

## 👨‍💻 Author

**Manideep Pothkan**  
Full-Stack Developer | DevOps Engineer

<p>
  <a href="https://github.com/P-Manideep"><img src="https://img.shields.io/badge/GitHub-P--Manideep-181717?logo=github" alt="GitHub" /></a>
  <a href="https://linkedin.com/in/manideep-pothkan"><img src="https://img.shields.io/badge/LinkedIn-Connect-0077B5?logo=linkedin" alt="LinkedIn" /></a>
</p>

---

## ⭐ Support

If you find this project useful, please consider giving it a ⭐ on GitHub!

<div align="center">
  <sub>Built with ❤️ by Manideep Pothkan</sub>
</div>
