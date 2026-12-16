/* ============================================================
   EISHERT BOT — demo-data.js
   All simulated data used across the frontend.
   ⚠ SIMULATED DATA — Not connected to any live exchange or API.
   ============================================================ */

const DEMO = {

  /* ── Account ─────────────────────────────────────────────── */
  account: {
    name: 'Alex Eishert',
    email: 'alex@eishertbot.io',
    equity: 12_847.52,
    available: 7_320.18,
    invested: 4_210.80,
    locked: 1_316.54,
    totalProfit: 3_142.60,
    totalLoss: -1_287.34,
    netPnL: 1_855.26,
    unrealisedPnL: 318.44,
    tradingFeesPaid: 87.42,
    joinDate: '2024-09-01',
    tier: 'Pro Trader',
  },

  /* ── Bot Status ──────────────────────────────────────────── */
  bot: {
    status: 'running',       // 'running' | 'stopped'
    exchange: 'Binance',
    market: 'Spot',
    mode: 'AI Autonomous',
    maxTradesPerDay: 5,
    tradesToday: 3,
    winToday: 2,
    lossToday: 1,
    winRate: 67.4,
    activePositions: 2,
    lastResearch: '2 minutes ago',
    nextResearch: 'In 13 minutes',
    currentSignal: 'BUY',
    analysisStatus: 'Analysing ETH/USDT',
    researchStatus: 'Complete',
  },

  /* ── Market Prices ───────────────────────────────────────── */
  prices: [
    { symbol: 'BTC',   name: 'Bitcoin',        price: 67_843.20, change: +2.14, volume: '28.4B', trend: 'up',   volatility: 'Medium', liquidity: 'Very High', ai: 'BUY' },
    { symbol: 'ETH',   name: 'Ethereum',       price: 3_521.88,  change: +1.78, volume: '14.2B', trend: 'up',   volatility: 'Medium', liquidity: 'Very High', ai: 'BUY' },
    { symbol: 'BNB',   name: 'BNB',            price: 598.44,    change: -0.42, volume: '1.8B',  trend: 'flat', volatility: 'Low',    liquidity: 'High',      ai: 'HOLD' },
    { symbol: 'SOL',   name: 'Solana',         price: 182.37,    change: +4.62, volume: '3.6B',  trend: 'up',   volatility: 'High',   liquidity: 'High',      ai: 'BUY' },
    { symbol: 'XRP',   name: 'XRP',            price: 0.6821,    change: -1.23, volume: '2.1B',  trend: 'down', volatility: 'Medium', liquidity: 'High',      ai: 'WAIT' },
    { symbol: 'ADA',   name: 'Cardano',        price: 0.5134,    change: +0.88, volume: '0.9B',  trend: 'up',   volatility: 'Medium', liquidity: 'Medium',    ai: 'HOLD' },
    { symbol: 'DOT',   name: 'Polkadot',       price: 8.42,      change: -2.11, volume: '0.5B',  trend: 'down', volatility: 'High',   liquidity: 'Medium',    ai: 'WAIT' },
    { symbol: 'MATIC', name: 'Polygon',        price: 0.8871,    change: +3.44, volume: '0.7B',  trend: 'up',   volatility: 'Medium', liquidity: 'Medium',    ai: 'BUY' },
    { symbol: 'AVAX',  name: 'Avalanche',      price: 36.82,     change: +1.92, volume: '0.6B',  trend: 'up',   volatility: 'High',   liquidity: 'Medium',    ai: 'HOLD' },
    { symbol: 'LINK',  name: 'Chainlink',      price: 14.76,     change: +5.33, volume: '0.8B',  trend: 'up',   volatility: 'High',   liquidity: 'Medium',    ai: 'BUY' },
  ],

  /* ── AI Decisions ────────────────────────────────────────── */
  aiDecisions: [
    {
      coin: 'ETH/USDT',
      signal: 'BUY',
      entry: '$3,498 – $3,528',
      stopLoss: '$3,380',
      takeProfit: '$3,720',
      positionSize: '$850',
      riskReward: '2.3:1',
      fees: '$1.70',
      technicalScore: 78,
      fundamentalScore: 82,
      riskScore: 'Low',
      explanation: 'ETH broke above the 50-day EMA with strong volume. RSI at 61 — not overbought. MACD bullish crossover confirmed on the 4H chart. Support cluster at $3,480 provides a solid base. Risk-to-reward ratio exceeds minimum threshold.',
      timestamp: 'Today, 14:32',
      status: 'active',
    },
    {
      coin: 'SOL/USDT',
      signal: 'BUY',
      entry: '$179 – $184',
      stopLoss: '$168',
      takeProfit: '$198',
      positionSize: '$620',
      riskReward: '2.0:1',
      fees: '$1.24',
      technicalScore: 72,
      fundamentalScore: 75,
      riskScore: 'Medium',
      explanation: 'SOL showing bullish flag pattern on 1H. High developer activity noted in research. Volume spike +220% above 20-day average. Ecosystem TVL growing week-on-week.',
      timestamp: 'Today, 13:18',
      status: 'active',
    },
    {
      coin: 'BTC/USDT',
      signal: 'HOLD',
      entry: '—',
      stopLoss: '—',
      takeProfit: '—',
      positionSize: '—',
      riskReward: '—',
      fees: '—',
      technicalScore: 55,
      fundamentalScore: 90,
      riskScore: 'Low',
      explanation: 'BTC fundamentals remain strong but price is near short-term resistance at $68,400. Waiting for a confirmed breakout or pullback to the $65,800 support zone before entering.',
      timestamp: 'Today, 12:45',
      status: 'inactive',
    },
    {
      coin: 'XRP/USDT',
      signal: 'REJECT',
      entry: '—',
      stopLoss: '—',
      takeProfit: '—',
      positionSize: '—',
      riskReward: '—',
      fees: '—',
      technicalScore: 38,
      fundamentalScore: 50,
      riskScore: 'High',
      explanation: 'XRP rejected. Regulatory uncertainty flagged in research database. Bearish divergence on RSI. Risk score exceeds allowed threshold. Trade skipped per risk management rules.',
      timestamp: 'Today, 11:50',
      status: 'rejected',
    },
  ],

  /* ── Candlestick patterns ────────────────────────────────── */
  patterns: [
    { name: 'Bullish Engulfing', type: 'bullish', reliability: 78, found: true,  timeframe: '4H' },
    { name: 'Doji',              type: 'neutral', reliability: 55, found: true,  timeframe: '1H' },
    { name: 'Hammer',            type: 'bullish', reliability: 72, found: false, timeframe: '4H' },
    { name: 'Morning Star',      type: 'bullish', reliability: 83, found: false, timeframe: '1D' },
    { name: 'Shooting Star',     type: 'bearish', reliability: 70, found: true,  timeframe: '1H' },
    { name: 'Bearish Engulfing', type: 'bearish', reliability: 76, found: false, timeframe: '4H' },
    { name: 'Three White Soldiers', type: 'bullish', reliability: 85, found: false, timeframe: '1D' },
    { name: 'Evening Star',      type: 'bearish', reliability: 80, found: false, timeframe: '1D' },
  ],

  /* ── Strategies ──────────────────────────────────────────── */
  strategies: [
    {
      name: 'Trend Following — EMA Cross',
      description: 'Enters long when the 20 EMA crosses above the 50 EMA, filtered by RSI above 50.',
      riskLevel: 'Medium',
      winRate: 62.4,
      maxDrawdown: -8.3,
      profitFactor: 1.84,
      totalTrades: 148,
      backtestPeriod: 'Jan 2023 – Dec 2023',
      entryConditions: ['20 EMA crosses above 50 EMA', 'RSI > 50', 'Volume above 20-day average'],
      exitConditions: ['20 EMA crosses below 50 EMA', 'RSI drops below 40', 'Stop-loss hit'],
      active: true,
    },
    {
      name: 'RSI Reversal',
      description: 'Buys when RSI reaches oversold levels on strong support zones.',
      riskLevel: 'Low',
      winRate: 58.1,
      maxDrawdown: -5.7,
      profitFactor: 1.62,
      totalTrades: 97,
      backtestPeriod: 'Jan 2023 – Dec 2023',
      entryConditions: ['RSI < 30', 'Price at key support', 'Bullish candle confirmation'],
      exitConditions: ['RSI reaches 65', 'Take-profit hit', 'Support broken'],
      active: false,
    },
    {
      name: 'MACD Momentum',
      description: 'Trades MACD histogram crossovers above the zero line with volume confirmation.',
      riskLevel: 'Medium-High',
      winRate: 54.8,
      maxDrawdown: -11.4,
      profitFactor: 1.48,
      totalTrades: 203,
      backtestPeriod: 'Jan 2023 – Dec 2023',
      entryConditions: ['MACD line crosses signal line above zero', 'Volume > 1.5× average'],
      exitConditions: ['MACD bearish crossover', 'Stop-loss triggered'],
      active: false,
    },
    {
      name: 'Breakout Scanner',
      description: 'Identifies consolidation ranges and enters on confirmed range breakouts.',
      riskLevel: 'High',
      winRate: 48.2,
      maxDrawdown: -15.2,
      profitFactor: 1.92,
      totalTrades: 76,
      backtestPeriod: 'Jan 2023 – Dec 2023',
      entryConditions: ['Price breaks consolidation high', 'Volume spike > 200% average', 'Retest confirmation'],
      exitConditions: ['Failed breakout (close below range)', 'Profit target reached'],
      active: false,
    },
  ],

  /* ── Knowledge documents ─────────────────────────────────── */
  documents: [
    { id: 1, name: 'Technical Analysis — Complete Guide.pdf', size: '4.2 MB', date: '2024-11-10', status: 'processed', pages: 318 },
    { id: 2, name: 'Crypto Risk Management Framework.pdf',    size: '1.8 MB', date: '2024-11-22', status: 'processed', pages: 94  },
    { id: 3, name: 'Candlestick Patterns Encyclopedia.pdf',   size: '6.1 MB', date: '2024-12-01', status: 'processed', pages: 412 },
    { id: 4, name: 'Bitcoin Whitepaper — Satoshi Nakamoto.pdf', size: '0.3 MB', date: '2024-12-05', status: 'processed', pages: 9 },
    { id: 5, name: 'DeFi Ecosystem Analysis 2024.pdf',        size: '2.9 MB', date: '2024-12-10', status: 'processing', pages: 156 },
    { id: 6, name: 'Algorithmic Trading Strategies.pdf',      size: '3.4 MB', date: '2024-12-14', status: 'pending',    pages: 228 },
  ],

  knowledgeInsights: [
    { type: 'Strategy',  text: 'EMA crossover with volume confirmation produces 62% win rate in trending markets.', source: 'Technical Analysis — Complete Guide.pdf, p. 142' },
    { type: 'Pattern',   text: 'Three White Soldiers pattern shows 85% reliability on daily timeframes after consolidation.', source: 'Candlestick Patterns Encyclopedia.pdf, p. 87' },
    { type: 'Risk',      text: 'Maximum risk per trade should not exceed 1–2% of account equity to survive drawdown periods.', source: 'Crypto Risk Management Framework.pdf, p. 23' },
    { type: 'Insight',   text: 'Bitcoin supply is capped at 21 million. Post-halving periods historically correlate with price appreciation.', source: 'Bitcoin Whitepaper, p. 4' },
    { type: 'Strategy',  text: 'RSI divergence combined with support-zone confluence increases entry accuracy significantly.', source: 'Technical Analysis — Complete Guide.pdf, p. 274' },
  ],

  /* ── Trade History ───────────────────────────────────────── */
  trades: [
    { id: 'EB-001', coin: 'ETH/USDT', type: 'BUY',  mode: 'AI',     entry: 3312.40, exit: 3498.80, amount: 0.26, fees: 1.72, pnl: +48.47, date: '2024-12-13', status: 'Closed' },
    { id: 'EB-002', coin: 'BTC/USDT', type: 'BUY',  mode: 'AI',     entry: 65420.00, exit: 67100.00, amount: 0.013, fees: 2.08, pnl: +21.84, date: '2024-12-12', status: 'Closed' },
    { id: 'EB-003', coin: 'SOL/USDT', type: 'BUY',  mode: 'Manual', entry: 176.20, exit: 169.40, amount: 3.5,   fees: 1.23, pnl: -23.80, date: '2024-12-12', status: 'Closed' },
    { id: 'EB-004', coin: 'BNB/USDT', type: 'BUY',  mode: 'AI',     entry: 582.10, exit: 597.80, amount: 1.5,   fees: 1.79, pnl: +23.55, date: '2024-12-11', status: 'Closed' },
    { id: 'EB-005', coin: 'ETH/USDT', type: 'SELL', mode: 'Manual', entry: 3540.00, exit: 3480.20, amount: 0.18, fees: 1.26, pnl: -10.76, date: '2024-12-10', status: 'Closed' },
    { id: 'EB-006', coin: 'SOL/USDT', type: 'BUY',  mode: 'AI',     entry: 168.90, exit: null,    amount: 3.5,  fees: 0.59, pnl: null, date: '2024-12-14', status: 'Open' },
    { id: 'EB-007', coin: 'ETH/USDT', type: 'BUY',  mode: 'AI',     entry: 3488.20, exit: null,   amount: 0.24, fees: 0.84, pnl: null, date: '2024-12-14', status: 'Open' },
    { id: 'EB-008', coin: 'LINK/USDT',type: 'BUY',  mode: 'AI',     entry: 13.42, exit: 14.68, amount: 42,    fees: 1.14, pnl: +52.92, date: '2024-12-09', status: 'Closed' },
    { id: 'EB-009', coin: 'AVAX/USDT',type: 'BUY',  mode: 'AI',     entry: 34.10, exit: 32.40, amount: 15,    fees: 0.98, pnl: -25.50, date: '2024-12-08', status: 'Closed' },
    { id: 'EB-010', coin: 'BTC/USDT', type: 'BUY',  mode: 'Manual', entry: 63800.00, exit: 65200.00, amount: 0.015, fees: 1.96, pnl: +21.00, date: '2024-12-07', status: 'Closed' },
  ],

  /* ── Payments / Wallet ───────────────────────────────────── */
  wallet: {
    totalBalance: 7320.18,
    usdtBalance: 5840.00,
    availableBalance: 7320.18,
    address: '0xA3f...9b2C4',
    network: 'TRC-20',
  },

  transactions: [
    { id: 'TX-881', type: 'Receive',  amount: +2000.00, currency: 'USDT', status: 'Completed', date: '2024-12-12', ref: 'Deposit from bank', fee: 0 },
    { id: 'TX-882', type: 'Send',     amount: -500.00,  currency: 'USDT', status: 'Completed', date: '2024-12-11', ref: 'Transfer to John D.', fee: 1.00 },
    { id: 'TX-883', type: 'P2P Sale', amount: +850.00,  currency: 'USDT', status: 'Completed', date: '2024-12-10', ref: 'P2P Order #P204', fee: 2.55 },
    { id: 'TX-884', type: 'Receive',  amount: +1500.00, currency: 'USDT', status: 'Completed', date: '2024-12-08', ref: 'Monthly deposit', fee: 0 },
    { id: 'TX-885', type: 'Send',     amount: -200.00,  currency: 'USDT', status: 'Pending',   date: '2024-12-14', ref: 'Payment to Supplier', fee: 0.50 },
    { id: 'TX-886', type: 'Receive',  amount: +320.00,  currency: 'USDT', status: 'Completed', date: '2024-12-06', ref: 'Trading profit withdrawal', fee: 0 },
  ],

    /* ── Risk Settings ───────────────────────────────────────── */
  riskSettings: {
    riskPerTrade: 1.5,
    dailyLossLimit: 5.0,
    maxDrawdown: 15.0,
    maxOpenPositions: 3,
    maxDailyTrades: 5,
    maxTotalExposure: 40.0,
    defaultStopLoss: 2.5,
    defaultTakeProfit: 5.0,
    tradingFeeAllowance: 0.1,
    slippageAllowance: 0.2,
    currentExposure: 32.8,
    dailyLossUsed: 1.2,
    warnings: [
      { level: 'medium', message: 'Current exposure at 32.8% — approaching 40% maximum limit.' },
    ],
  },

  /* ── Autonomous Research Feed ────────────────────────────── */
  researchFeed: [
    { category: 'Technical Analysis',       coin: 'ETH',  status: 'Complete',    summary: 'Bullish structure confirmed. EMA alignment positive. RSI at 61.', quality: 4, source: 'Price data', date: '14 mins ago' },
    { category: 'Market Performance',       coin: 'BTC',  status: 'Complete',    summary: 'BTC dominance at 52.3%. Institutional inflows up 18% this week.', quality: 5, source: 'On-chain data', date: '31 mins ago' },
    { category: 'Blockchain Activity',      coin: 'SOL',  status: 'Complete',    summary: 'Transaction throughput at 3,200 TPS. Network fees stable.', quality: 4, source: 'Blockchain explorer', date: '1 hr ago' },
    { category: 'Developer Activity',       coin: 'ETH',  status: 'Complete',    summary: 'GitHub commits: 847 this week. 4 major protocol upgrades pending.', quality: 5, source: 'GitHub API', date: '2 hrs ago' },
    { category: 'Liquidity & Volume',       coin: 'BTC',  status: 'Complete',    summary: 'Spot volume at $28.4B. Order book depth healthy at all major levels.', quality: 4, source: 'Exchange data', date: '2 hrs ago' },
    { category: 'Regulatory Developments',  coin: 'XRP',  status: 'Flagged',     summary: 'SEC case status update pending. Regulatory risk elevated for XRP.', quality: 3, source: 'Public records', date: '3 hrs ago' },
    { category: 'Tokenomics',               coin: 'LINK', status: 'Complete',    summary: 'LINK staking rewards stable. Circulating supply growing at 2.1% annually.', quality: 4, source: 'Token data', date: '4 hrs ago' },
    { category: 'Market News',              coin: 'BTC',  status: 'In Progress', summary: 'Reviewing macro news impact on crypto markets…', quality: 0, source: 'News APIs', date: 'Now' },
  ],

  /* ── Notifications ───────────────────────────────────────── */
  notifications: [
    { id: 1, type: 'success', title: 'Trade Executed', message: 'Bought 0.26 ETH at $3,312.40', time: '2 mins ago', read: false },
    { id: 2, type: 'info',    title: 'Research Complete', message: 'ETH/USDT analysis updated with new BUY signal', time: '14 mins ago', read: false },
    { id: 3, type: 'warning', title: 'Risk Alert', message: 'Exposure approaching 40% maximum limit', time: '1 hr ago', read: true },
    { id: 4, type: 'success', title: 'Take-Profit Hit', message: 'BNB/USDT closed at $597.80 — Profit: $23.55', time: '3 hrs ago', read: true },
    { id: 5, type: 'danger',  title: 'XRP Trade Rejected', message: 'Risk threshold exceeded. Trade skipped.', time: '4 hrs ago', read: true },
    { id: 6, type: 'info',    title: 'Bot Started', message: 'EISHERT BOT is now running in AI Autonomous mode', time: '8 hrs ago', read: true },
    { id: 7, type: 'success', title: 'P2P Order Completed', message: 'Sold 100 USDT to CryptoKing_ZA — R1,892.00', time: '2024-12-10', read: true },
  ],

  /* ── Reports ─────────────────────────────────────────────── */
  dailyReport: {
    date: '2024-12-14',
    marketConditions: 'Moderately bullish. BTC led gains. Altcoins following with strong momentum.',
    tradesExecuted: 3,
    profits: 70.31,
    losses: -23.80,
    fees: 3.12,
    netPerformance: 43.39,
    winRate: 66.7,
    researchCompleted: 8,
    recommendations: [
      'Consider increasing SOL position sizing — research confidence high.',
      'Monitor XRP for regulatory news before re-evaluating.',
      'BTC consolidation phase may present re-entry opportunity at $65,800.',
    ],
    mistakes: ['Premature exit on SOL short — missed additional downside.'],
  },

  /* ── Equity Chart Data (last 30 days) ────────────────────── */
  equityHistory: [
    9800, 9920, 10100, 9880, 10200, 10450, 10380, 10620, 10900, 11050,
    10820, 11200, 11480, 11320, 11600, 11750, 11900, 11680, 12100, 12280,
    12050, 12400, 12620, 12480, 12700, 12840, 12620, 12900, 13100, 12848,
  ],

  /* ── P&L Monthly ─────────────────────────────────────────── */
  monthlyPnL: [
    { month: 'Jul', profit: 420, loss: -180 },
    { month: 'Aug', profit: 610, loss: -240 },
    { month: 'Sep', profit: 380, loss: -310 },
    { month: 'Oct', profit: 720, loss: -190 },
    { month: 'Nov', profit: 580, loss: -210 },
    { month: 'Dec', profit: 432, loss: -157 },
  ],

  /* ── Candle Data (simulated OHLCV for drawing) ───────────── */
  generateCandles(count = 60) {
    const candles = [];
    let price = 3400;
    const now = Date.now();
    for (let i = count; i >= 0; i--) {
      const open  = price;
      const move  = (Math.random() - 0.47) * 60;
      const close = Math.max(2800, open + move);
      const high  = Math.max(open, close) + Math.random() * 25;
      const low   = Math.min(open, close) - Math.random() * 25;
      const vol   = 400 + Math.random() * 1200;
      candles.push({ open, high, low, close, vol, time: now - i * 4 * 3600000 });
      price = close;
    }
    return candles;
  },
};
