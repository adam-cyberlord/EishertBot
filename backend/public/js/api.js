/* ============================================================
   EISHERT BOT — API Client
   Wraps all backend REST calls. If the backend is unavailable or
   returns an error, functions fall back to DEMO data so the UI
   continues to function in demo mode.

   Use the local FastAPI port during development and the current origin
   for deployed frontends served alongside the API.
   ============================================================ */

const API_ORIGIN = ['localhost', '127.0.0.1'].includes(window.location.hostname)
  ? 'http://localhost:8000'
  : window.location.origin;
const API_BASE = `${API_ORIGIN}/api`;
let _accessToken = null;
let _apiAvailable = false;

// ── Token management ──────────────────────────────────────────
const Auth = {
  setToken(token) {
    _accessToken = token;
    try { localStorage.setItem('eb_token', token); } catch (_) {}
  },
  getToken() {
    if (_accessToken) return _accessToken;
    try { _accessToken = localStorage.getItem('eb_token'); } catch (_) {}
    return _accessToken;
  },
  clearToken() {
    _accessToken = null;
    try { localStorage.removeItem('eb_token'); } catch (_) {}
  },
  isLoggedIn() { return !!this.getToken(); },
};

// ── Core fetch wrapper ────────────────────────────────────────
async function apiFetch(path, options = {}) {
  const token = Auth.getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });
    if (res.status === 401) {
      Auth.clearToken();
      window.location.reload();
      return null;
    }
    const data = await res.json();
    _apiAvailable = true;
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  } catch (err) {
    _apiAvailable = false;
    console.warn(`[API] ${path} failed:`, err.message);
    return null;
  }
}

async function apiGet(path)        { return apiFetch(path, { method: 'GET' }); }
async function apiPost(path, body) { return apiFetch(path, { method: 'POST', body: JSON.stringify(body) }); }
async function apiPatch(path, body){ return apiFetch(path, { method: 'PATCH', body: JSON.stringify(body) }); }

// ── Health check ──────────────────────────────────────────────
async function checkBackendHealth() {
  try {
    const res = await fetch(`${API_ORIGIN}/health`, { method: 'GET' });
    const data = await res.json();
    _apiAvailable = data.status === 'ok';
    return _apiAvailable;
  } catch (_) {
    _apiAvailable = false;
    return false;
  }
}

// ── Auth API ──────────────────────────────────────────────────
const AuthAPI = {
  async login(email, password) {
    const data = await apiPost('/auth/login', { email, password });
    if (data?.access_token) {
      Auth.setToken(data.access_token);
      return { success: true, user: data.user };
    }
    return { success: false, error: data?.detail || 'Login failed' };
  },

  async register(email, name, password) {
    const data = await apiPost('/auth/register', { email, name, password });
    if (data?.user_id) return { success: true };
    return { success: false, error: data?.detail || 'Registration failed' };
  },

  async logout() {
    await apiPost('/auth/logout', {});
    Auth.clearToken();
  },

  async getMe() {
    return apiGet('/auth/me');
  },
};

// ── Bot Control API ───────────────────────────────────────────
const BotAPI = {
  async getStatus()  { return apiGet('/bot/status'); },
  async start()      { return apiPost('/bot/start', {}); },
  async stop(reason) { return apiPost('/bot/stop', { reason }); },
  async getRiskStatus() { return apiGet('/bot/risk-status'); },
};

// ── Exchange API ──────────────────────────────────────────────
const ExchangeAPI = {
  async getStatus()       { return apiGet('/exchange/status'); },
  async getBalance()      { return apiGet('/exchange/balance'); },
  async getTicker(symbol) { return apiGet(`/exchange/market/ticker/${symbol}`); },
  async getAllTickers()    { return apiGet('/exchange/market/tickers'); },
  async getAnalysis(symbol, timeframe = '4h') {
    return apiGet(`/exchange/market/analysis/${symbol}?timeframe=${timeframe}`);
  },
};

// ── Trading API ───────────────────────────────────────────────
const TradingAPI = {
  async getPositions()       { return apiGet('/trading/positions'); },
  async getHistory(limit = 50) { return apiGet(`/trading/history?limit=${limit}`); },
  async getOrders(limit = 50)  { return apiGet(`/trading/orders?limit=${limit}`); },
  async getPerformance(period = 'all') { return apiGet(`/trading/performance?period=${period}`); },
  async getUnrealisedPnl()   { return apiGet('/trading/unrealised-pnl'); },
  async closePosition(id, reason = 'manual') {
    return apiPost(`/trading/positions/${id}/close`, { exit_reason: reason });
  },
};

// ── Manual Trading API ────────────────────────────────────────
const ManualAPI = {
  async validate(order) { return apiPost('/manual-trading/validate', order); },
  async submit(order)   { return apiPost('/manual-trading/submit', { ...order, confirmed: true }); },
};

// ── Risk API ──────────────────────────────────────────────────
const RiskAPI = {
  async getConfig()         { return apiGet('/risk/config'); },
  async updateConfig(data)  { return apiPatch('/risk/config', data); },
  async getDailyStatus()    { return apiGet('/risk/daily-status'); },
};

// ── Payments API ──────────────────────────────────────────────
const PaymentsAPI = {
  async getWallet(network = 'TRC-20') { return apiGet(`/payments/wallet?network=${network}`); },
  async getTransactions(limit = 50)   { return apiGet(`/payments/transactions?limit=${limit}`); },
  async getRequests()                  { return apiGet('/payments/requests'); },
  async createRequest(data)            { return apiPost('/payments/requests', data); },
  async initiatesSend(data)            { return apiPost('/payments/send', { ...data, confirmed: true }); },
};

// ── Notifications API ─────────────────────────────────────────
const NotificationsAPI = {
  async getAll(unreadOnly = false) {
    return apiGet(`/notifications?unread_only=${unreadOnly}`);
  },
  async markRead(id) { return apiPost(`/notifications/${id}/read`, {}); },
  async markAllRead() { return apiPost('/notifications/mark-all-read', {}); },
};

// ── AI / Research API ─────────────────────────────────────────
const AIAPI = {
  async chat(message) { return apiPost('/ai/chat', { message }); },
  async research(symbol) { return apiPost(`/ai/research/${symbol}`, {}); },
  async getReports(symbol) {
    const q = symbol ? `?symbol=${symbol}` : '';
    return apiGet(`/ai/research/reports${q}`);
  },
  async searchKnowledge(query, category) {
    const q = `?query=${encodeURIComponent(query)}${category ? `&category=${category}` : ''}`;
    return apiGet(`/ai/knowledge/search${q}`);
  },
  async getLessons(symbol) {
    const q = symbol ? `?symbol=${symbol}` : '';
    return apiGet(`/ai/memory/lessons${q}`);
  },
};

// ── API availability indicator ────────────────────────────────
function isApiAvailable() { return _apiAvailable; }

function showApiModeBanner() {
  const existing = document.getElementById('api-mode-banner');
  if (existing) return;
  const banner = document.createElement('div');
  banner.id = 'api-mode-banner';
  banner.style.cssText = (
    'position:fixed;bottom:16px;right:16px;z-index:9999;'
    + 'background:#1a2744;border:1px solid #d4a853;border-radius:8px;'
    + 'padding:8px 14px;font-size:12px;color:#d4a853;'
    + 'display:flex;align-items:center;gap:8px;'
  );
  banner.innerHTML = `
    <span style="width:8px;height:8px;border-radius:50%;background:${_apiAvailable ? '#22c55e' : '#ef4444'};display:inline-block;"></span>
    ${_apiAvailable ? 'Live Backend' : 'Demo Mode (Backend offline)'}
  `;
  document.body.appendChild(banner);
  setTimeout(() => { if (banner.parentNode) banner.remove(); }, 4000);
}

// ── Settings / API Keys API ───────────────────────────────────
const SettingsAPI = {
  async getIntegrations()         { return apiGet('/settings/integrations'); },
  async getHealth()               { return apiGet('/settings/health'); },
  async saveOpenAI(key, model)    { return apiPost('/settings/openai', { api_key: key, model }); },
  async testOpenAI()              { return apiPost('/settings/openai/test', {}); },
  async deleteOpenAI()            { return apiFetch('/settings/openai', { method: 'DELETE' }); },
  async saveBybit(key, sec, test) { return apiPost('/settings/bybit', { api_key: key, api_secret: sec, is_testnet: test }); },
  async testBybit()               { return apiPost('/settings/bybit/test', {}); },
  async deleteBybit()             { return apiFetch('/settings/bybit', { method: 'DELETE' }); },
};

// ── TradingView API (keyless official widget integration) ─────
const TradingViewAPI = {
  async getStatus()  { return apiGet('/settings/tradingview'); },
  async saveConfig(embed_enabled) {
    return apiPost('/settings/tradingview', { embed_enabled });
  },
  async testAvailability() { return apiPost('/settings/tradingview/test', {}); },
  async resetConfig() { return apiFetch('/settings/tradingview', { method: 'DELETE' }); },
};

// Official TradingView widget loader (https://s3.tradingview.com/tv.js).
// Loaded only when embeds are enabled — no credentials involved.
let _tvScriptLoading = null;

function ensureTradingViewScript() {
  if (window.TradingView) return Promise.resolve(true);
  if (_tvScriptLoading) return _tvScriptLoading;
  _tvScriptLoading = new Promise(resolve => {
    const s = document.createElement('script');
    s.src = 'https://s3.tradingview.com/tv.js';
    s.async = true;
    s.onload  = () => resolve(true);
    s.onerror = () => resolve(false);
    document.head.appendChild(s);
  });
  return _tvScriptLoading;
}

// Map EISHERT timeframe labels to TradingView widget interval codes.
const TV_INTERVAL_MAP = {
  '1m':'1','5m':'5','15m':'15','30m':'30','1h':'60','4h':'240','1d':'D','1w':'W',
};

function mountTradingViewWidget(containerId, baseSymbol, timeframe) {
  const container = document.getElementById(containerId);
  if (!container || !window.TradingView) return false;
  container.innerHTML = '';
  const sym = `${String(baseSymbol || 'ETH').toUpperCase()}USDT`;
  const interval = TV_INTERVAL_MAP[timeframe] || '240';
  new window.TradingView.widget({
    container_id: containerId,
    symbol: `BYBIT:${sym}.P`,       // official symbol path for Bybit-listed pairs
    interval,
    theme: 'dark',
    style: '1',
    locale: 'en',
    autosize: true,
    allow_symbol_change: true,
    studies: ['RSI@tv-basicstudies', 'MASimple@tv-basicstudies', 'BB@tv-basicstudies'],
  });
  return true;
}
