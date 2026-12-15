# EISHERT BOT — Frontend

**Intelligent Trading. Disciplined Decisions.**

> ⚠️ This is **Prompt 1 of 4** — the complete frontend stage.  
> No backend, no live exchange connection, no real AI intelligence, no real payments.  
> All data is clearly labelled as simulated.

---

## 🚀 How to Run

No build step required. Open directly in any modern browser:

```
eishert-bot/index.html
```

**Recommended:** Use VS Code Live Server or any local HTTP server to avoid browser file-protocol restrictions:

```bash
# Option 1 — Python (built-in)
cd eishert-bot
python3 -m http.server 8080
# Then open: http://localhost:8080

# Option 2 — Node.js npx
cd eishert-bot
npx serve .
# Then open the URL printed in the terminal

# Option 3 — VS Code
# Install "Live Server" extension → right-click index.html → "Open with Live Server"
```

**Demo login:** Enter any email and any password on the login screen — no real authentication in this stage.

---

## 📁 Project Structure

```
eishert-bot/
│
├── index.html              ← Single-page application entry point
│
├── assets/
│   ├── logo.svg            ← Full EISHERT BOT logo (SVG)
│   └── app-icon.svg        ← Compact app icon (SVG)
│
├── css/
│   ├── style.css           ← CSS variables, reset, auth, splash, layout
│   ├── components.css      ← Buttons, cards, tables, forms, badges
│   ├── dashboard.css       ← Section-specific styles for all 13 pages
│   └── responsive.css      ← Breakpoints: 1280 / 1024 / 768 / 480px
│
├── js/
│   ├── demo-data.js        ← All simulated data (account, trades, prices…)
│   ├── navigation.js       ← Sidebar routing, mobile drawer, notifications
│   ├── dashboard.js        ← Dashboard charts, bot controls, activity feed
│   ├── trading.js          ← AI Trading, Manual Trading, Strategy Lab
│   ├── market.js           ← Market Scanner, Candlestick Intelligence
│   ├── knowledge.js        ← Knowledge Centre, PDF upload UI
│   ├── payments.js         ← Eishert Payments + P2P Trading
│   ├── reports.js          ← Risk Management, Trade History, Reports, Settings
│   └── app.js              ← Master controller: splash → auth → app
│
└── README.md
```

---

## 🗂 Application Sections

| # | Section | Description |
|---|---------|-------------|
| 1 | **Dashboard** | Central command centre — equity chart, bot controls, market overview, activity feed |
| 2 | **AI Trading** | AI decisions with signal explanations, research activity feed, confidence scores |
| 3 | **Manual Trading** | Buy/Sell form with market/limit orders, 25/50/75/100% quick-select |
| 4 | **Market Scanner** | 10-coin table with search, sort, trend filter, watchlist, coin detail modal |
| 5 | **Candlestick Intelligence** | Canvas chart with EMA overlays, volume bars, RSI/MACD/MA indicators, pattern detection |
| 6 | **Strategy Laboratory** | 4 strategies with win rate, drawdown, profit factor, entry/exit conditions |
| 7 | **Knowledge Centre** | PDF drag-drop upload, document list, extracted insights panel |
| 8 | **Eishert Payments** | USDT wallet, receive/send/request modals, transaction history |
| 9 | **P2P Trading** | P2P offer listings, buy/sell switch, order status trail, order history |
| 10 | **Risk Management** | Editable risk parameters, exposure progress bars, warning alerts |
| 11 | **Trade History** | Full trade table with 7 filter chips, trade detail modal |
| 12 | **AI Reports** | Daily performance report, equity chart, recommendations, identified mistakes |
| 13 | **Settings** | Account, Exchange API, AI, Trading, Appearance, Security panels |

---

## 🎮 Key Interactions to Test

- **Splash screen** → auto-advances to login after ~3 seconds
- **Login** → any email + password → enters the app
- **Stop Bot / Start Bot** → confirmation modal → status updates everywhere
- **Market Scanner** → search, sort columns, filter by trend, star watchlist, click Details
- **Manual Trading** → select coin, buy/sell, 25%/50%/75%/100% → confirm order modal
- **Candlestick** → switch symbol, switch timeframe → chart and indicators update
- **Patterns** → click any pattern name → explanation modal
- **Knowledge Centre** → drag a PDF onto the upload zone → simulates processing
- **Payments** → Receive / Send / Request buttons → modals with live fee calculation
- **P2P Trading** → switch Buy/Sell → click offer → amount input with live ZAR calculation
- **Trade History** → click filter chips → click any row → trade detail modal
- **Settings** → switch between 6 settings panels
- **Notifications** → bell icon → slide-in panel
- **Mobile** → resize browser below 768px → sidebar collapses → hamburger menu appears

---

## 🏗 Architecture Notes for Prompt 2 and 3

The frontend is structured to accept a backend without redesign:

| Component | Current state | Future hook-in |
|-----------|--------------|----------------|
| `demo-data.js` | Provides all data | Replace with `fetch()` calls to REST API |
| Auth forms | Demo simulation | POST to `/api/auth/login`, `/api/auth/register` |
| Bot controls | UI state only | WebSocket or polling for live bot state |
| Market prices | Static array | WebSocket from exchange market data feed |
| Candlestick chart | Generated OHLCV | Replace `generateCandles()` with exchange OHLCV API |
| AI decisions | Hardcoded objects | Fetch from AI engine endpoint |
| Manual orders | Simulated confirm | POST to exchange order API via backend |
| Payments | Simulated modals | Connect to payment gateway / USDT wallet service |
| P2P offers | Static array | Pull from supported P2P platform API |
| Knowledge Centre | UI only | POST PDF to backend → extraction service |
| Risk engine | Frontend display | Backend enforces all limits independently |

---

## ⚠️ Important Disclaimers

- All prices, balances, trades and reports are **simulated demo data**
- No real cryptocurrency trades are executed
- No real money is sent or received
- No real exchange API is connected
- PDF files uploaded are not actually processed in this stage
- Password and 2FA fields do not connect to real authentication
- This frontend is Prompt 1 of a 4-stage build

---

## 🛠 Technology

- **HTML5** — semantic, accessible markup
- **CSS3** — custom properties, grid, flexbox, canvas, animations
- **Vanilla JavaScript** — no frameworks, no dependencies
- **SVG** — custom-built logo and icons

---

**EISHERT BOT** — *Intelligent Trading. Disciplined Decisions.*
