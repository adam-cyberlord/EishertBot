/* ============================================================
   EISHERT BOT — market.js
   Market Scanner + Candlestick Intelligence
   ⚠ SIMULATED DATA
   ============================================================ */

const Market = (() => {

  const fmt  = (n, d = 2) => n?.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }) ?? '—';
  const fmtU = n => '$' + fmt(n);

  /* ══════════════════════════════════════════════════════════
     MARKET SCANNER
  ══════════════════════════════════════════════════════════ */

  let scannerData   = [...DEMO.prices];
  let watchlist     = new Set(['BTC', 'ETH', 'SOL']);
  let sortField     = 'symbol';
  let sortAsc       = true;
  let filterTrend   = 'all';
  let searchQuery   = '';

  function getFilteredData() {
    let data = [...scannerData];

    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      data = data.filter(p => p.symbol.toLowerCase().includes(q) || p.name.toLowerCase().includes(q));
    }

    if (filterTrend !== 'all') {
      data = data.filter(p => p.trend === filterTrend);
    }

    data.sort((a, b) => {
      let va = a[sortField], vb = b[sortField];
      if (typeof va === 'string') va = va.toLowerCase();
      if (typeof vb === 'string') vb = vb.toLowerCase();
      return sortAsc ? (va > vb ? 1 : -1) : (va < vb ? 1 : -1);
    });

    return data;
  }

  function renderScannerTable() {
    const tbody = document.getElementById('scanner-tbody');
    if (!tbody) return;

    const data = getFilteredData();

    if (data.length === 0) {
      tbody.innerHTML = `<tr><td colspan="10" style="text-align:center;padding:32px;color:var(--text-muted);">No coins match your filter.</td></tr>`;
      return;
    }

    tbody.innerHTML = data.map(p => {
      const trendIcon = p.trend === 'up' ? '📈' : p.trend === 'down' ? '📉' : '➡️';
      const trendClass = p.trend === 'up' ? 'trend-up' : p.trend === 'down' ? 'trend-down' : 'trend-flat';
      const inWatchlist = watchlist.has(p.symbol);
      const aiColor = { BUY: 'badge-green', SELL: 'badge-red', HOLD: 'badge-blue', WAIT: 'badge-gold', REJECT: 'badge-grey' }[p.ai] || 'badge-grey';

      return `
        <tr data-symbol="${p.symbol}">
          <td>
            <button class="watchlist-star btn btn-ghost btn-sm" data-symbol="${p.symbol}" title="Toggle watchlist"
              style="font-size:1.1rem;padding:2px 6px;">${inWatchlist ? '⭐' : '☆'}</button>
          </td>
          <td>
            <div style="display:flex;align-items:center;gap:10px;">
              <div class="coin-icon coin-${p.symbol}">${p.symbol[0]}</div>
              <div>
                <div class="cell-primary">${p.symbol}</div>
                <div style="font-size:.74rem;color:var(--text-muted);">${p.name}</div>
              </div>
            </div>
          </td>
          <td class="cell-primary">${fmtU(p.price)}</td>
          <td class="${p.change >= 0 ? 'text-green' : 'text-red'}">${p.change >= 0 ? '+' : ''}${p.change.toFixed(2)}%</td>
          <td class="hide-mobile">${p.volume}</td>
          <td class="${trendClass} hide-mobile">${trendIcon} ${p.trend.charAt(0).toUpperCase() + p.trend.slice(1)}</td>
          <td class="hide-mobile">
            <span class="badge ${p.volatility === 'High' ? 'badge-red' : p.volatility === 'Low' ? 'badge-green' : 'badge-gold'}">${p.volatility}</span>
          </td>
          <td class="hide-mobile">
            <span class="badge badge-grey">${p.liquidity}</span>
          </td>
          <td><span class="badge ${aiColor}">${p.ai}</span></td>
          <td>
            <button class="btn btn-outline btn-sm view-coin-btn" data-symbol="${p.symbol}">Details</button>
          </td>
        </tr>`;
    }).join('');

    // Watchlist stars
    tbody.querySelectorAll('.watchlist-star').forEach(btn => {
      btn.addEventListener('click', e => {
        e.stopPropagation();
        const sym = btn.dataset.symbol;
        if (watchlist.has(sym)) watchlist.delete(sym);
        else watchlist.add(sym);
        renderScannerTable();
      });
    });

    // View details
    tbody.querySelectorAll('.view-coin-btn').forEach(btn => {
      btn.addEventListener('click', () => showCoinDetail(btn.dataset.symbol));
    });
  }

  function showCoinDetail(symbol) {
    const p = DEMO.prices.find(x => x.symbol === symbol);
    if (!p) return;

    const aiDecision = DEMO.aiDecisions.find(d => d.coin.startsWith(symbol));
    App.showModal({
      title: `${symbol}/USDT — Market Detail`,
      body: `
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
          <div class="coin-icon coin-${p.symbol}" style="width:48px;height:48px;font-size:1.1rem;">${p.symbol[0]}</div>
          <div>
            <div style="font-size:1.3rem;font-weight:800;">${fmtU(p.price)}</div>
            <div class="${p.change >= 0 ? 'text-green' : 'text-red'}" style="font-size:.88rem;font-weight:600;">
              ${p.change >= 0 ? '▲' : '▼'} ${Math.abs(p.change).toFixed(2)}% (24h)
            </div>
          </div>
        </div>
        <div class="info-row"><span class="info-row-label">Name</span><span class="info-row-value">${p.name}</span></div>
        <div class="info-row"><span class="info-row-label">24h Volume</span><span class="info-row-value">${p.volume}</span></div>
        <div class="info-row"><span class="info-row-label">Trend</span><span class="info-row-value">${p.trend}</span></div>
        <div class="info-row"><span class="info-row-label">Volatility</span><span class="info-row-value">${p.volatility}</span></div>
        <div class="info-row"><span class="info-row-label">Liquidity</span><span class="info-row-value">${p.liquidity}</span></div>
        <div class="info-row"><span class="info-row-label">AI Assessment</span>
          <span class="signal-badge signal-${p.ai}">${p.ai}</span>
        </div>
        ${aiDecision ? `<div style="margin-top:12px;padding:12px;background:var(--bg-input);border-radius:var(--radius-md);font-size:.84rem;color:var(--text-secondary);border-left:3px solid var(--gold);">${aiDecision.explanation}</div>` : ''}
        <div class="demo-badge mt-16">⚡ SIMULATED DATA — Not from a live exchange</div>`,
      confirmText: 'Close',
      confirmClass: 'btn-outline',
    });
  }

  /* ── Live data loading ───────────────────────────────────── */
  async function loadLiveTickers() {
    const statusEl = document.getElementById('scanner-live-status');
    if (statusEl) statusEl.textContent = 'Loading live data…';

    const data = await ExchangeAPI.getAllTickers();
    if (!data || !data.tickers || !data.tickers.length) {
      if (statusEl) statusEl.textContent = '⚡ Demo data (backend offline)';
      return;
    }

    // Map Bybit tickers to scanner format, keep only USDT pairs with volume
    const liveMap = {};
    data.tickers.forEach(t => {
      if (!t.symbol.endsWith('USDT')) return;
      const sym = t.symbol.replace('USDT', '');
      liveMap[sym] = t;
    });

    // Merge with DEMO data (use live price/change/volume, keep DEMO name/AI fields)
    scannerData = DEMO.prices.map(p => {
      const live = liveMap[p.symbol];
      if (!live) return p;
      const change = parseFloat(live.change_24h) || p.change;
      return {
        ...p,
        price:      parseFloat(live.last_price) || p.price,
        change,
        volume:     _fmtVolume(live.turnover_24h),
        trend:      change > 1 ? 'up' : change < -1 ? 'down' : 'flat',
        volatility: Math.abs(change) > 5 ? 'High' : Math.abs(change) > 2 ? 'Medium' : 'Low',
      };
    });

    // Add extra top-volume pairs not in DEMO
    data.tickers.slice(0, 30).forEach(t => {
      if (!t.symbol.endsWith('USDT')) return;
      const sym = t.symbol.replace('USDT', '');
      if (scannerData.find(x => x.symbol === sym)) return;
      const change = parseFloat(t.change_24h) || 0;
      scannerData.push({
        symbol: sym,
        name: sym,
        price: parseFloat(t.last_price) || 0,
        change,
        volume: _fmtVolume(t.turnover_24h),
        trend: change > 1 ? 'up' : change < -1 ? 'down' : 'flat',
        volatility: Math.abs(change) > 5 ? 'High' : Math.abs(change) > 2 ? 'Medium' : 'Low',
        liquidity: parseFloat(t.volume_24h) > 1_000_000 ? 'High' : 'Medium',
        ai: 'WAIT',
      });
    });

    renderScannerTable();
    if (statusEl) {
      statusEl.textContent = `🟢 Live — ${new Date().toLocaleTimeString()}`;
      statusEl.style.color = 'var(--green)';
    }
  }

  function _fmtVolume(v) {
    if (!v && v !== 0) return 'N/A';
    const n = parseFloat(v);
    if (n >= 1e9)  return (n / 1e9).toFixed(1) + 'B';
    if (n >= 1e6)  return (n / 1e6).toFixed(1) + 'M';
    if (n >= 1e3)  return (n / 1e3).toFixed(1) + 'K';
    return n.toFixed(2);
  }

  function initScanner() {
    renderScannerTable();

    // Load live data from backend
    loadLiveTickers();

    // Refresh every 30 seconds
    if (window._scannerInterval) clearInterval(window._scannerInterval);
    window._scannerInterval = setInterval(loadLiveTickers, 30_000);

    // Search
    const searchEl = document.getElementById('scanner-search-input');
    if (searchEl) {
      searchEl.addEventListener('input', () => {
        searchQuery = searchEl.value;
        renderScannerTable();
      });
    }

    // Trend filter chips
    document.querySelectorAll('.scanner-filter-chip').forEach(chip => {
      chip.addEventListener('click', () => {
        document.querySelectorAll('.scanner-filter-chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        filterTrend = chip.dataset.trend;
        renderScannerTable();
      });
    });

    // Sortable headers
    document.querySelectorAll('.scanner-th[data-sort]').forEach(th => {
      th.addEventListener('click', () => {
        const field = th.dataset.sort;
        if (sortField === field) sortAsc = !sortAsc;
        else { sortField = field; sortAsc = true; }
        renderScannerTable();
      });
    });
  }

  /* ══════════════════════════════════════════════════════════
     CANDLESTICK INTELLIGENCE
  ══════════════════════════════════════════════════════════ */

  let candleData     = DEMO.generateCandles(80);
  let candleTimeframe = '4H';
  let candleSymbol    = 'ETH';

  function drawCandleChart() {
    const canvas = document.getElementById('candlestick-canvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const W   = canvas.offsetWidth || 800;
    const H   = canvas.offsetHeight || 300;
    canvas.width  = W;
    canvas.height = H;
    ctx.clearRect(0, 0, W, H);

    const data   = candleData.slice(-60);
    const padL   = 10, padR = 10, padT = 20, padB = 30;
    const plotW  = W - padL - padR;
    const plotH  = H - padT - padB;

    const highs = data.map(c => c.high);
    const lows  = data.map(c => c.low);
    const maxP  = Math.max(...highs) * 1.002;
    const minP  = Math.min(...lows)  * 0.998;
    const range = maxP - minP;

    const candleW = Math.max(3, (plotW / data.length) * 0.65);
    const gap     = plotW / data.length;

    const xOf = i => padL + i * gap + gap / 2;
    const yOf = p => padT + plotH - ((p - minP) / range) * plotH;

    // Grid lines
    ctx.strokeStyle = 'rgba(255,255,255,0.05)';
    ctx.lineWidth   = 1;
    for (let g = 0; g <= 4; g++) {
      const y = padT + (g / 4) * plotH;
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      const price = maxP - (g / 4) * range;
      ctx.fillStyle = 'rgba(138,155,181,0.6)';
      ctx.font = '10px Segoe UI';
      ctx.textAlign = 'left';
      ctx.fillText('$' + fmt(price, 0), 2, y - 2);
    }

    // Candles
    data.forEach((c, i) => {
      const x    = xOf(i);
      const bull = c.close >= c.open;
      const col  = bull ? '#26E07F' : '#E84040';

      // Wick
      ctx.strokeStyle = col;
      ctx.lineWidth   = 1;
      ctx.beginPath();
      ctx.moveTo(x, yOf(c.high));
      ctx.lineTo(x, yOf(c.low));
      ctx.stroke();

      // Body
      const bodyTop = yOf(Math.max(c.open, c.close));
      const bodyH   = Math.max(1, Math.abs(yOf(c.open) - yOf(c.close)));
      ctx.fillStyle = bull ? 'rgba(38,224,127,0.85)' : 'rgba(232,64,64,0.85)';
      ctx.beginPath();
      ctx.roundRect?.(x - candleW / 2, bodyTop, candleW, bodyH, 1);
      ctx.fill();
    });

    // 20 EMA overlay
    function ema(arr, period) {
      const k = 2 / (period + 1);
      let result = [arr[0]];
      for (let i = 1; i < arr.length; i++) {
        result.push(arr[i] * k + result[i - 1] * (1 - k));
      }
      return result;
    }

    const closes = data.map(c => c.close);
    const ema20  = ema(closes, 20);
    const ema50  = ema(closes, 50);

    [[ema20, '#F4C430', '20 EMA'], [ema50, '#4A9EFF', '50 EMA']].forEach(([vals, color, label]) => {
      ctx.beginPath();
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.5;
      ctx.setLineDash([]);
      vals.forEach((v, i) => {
        const px = xOf(i), py = yOf(v);
        i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
      });
      ctx.stroke();
    });

    // Volume bars (bottom)
    const maxVol = Math.max(...data.map(c => c.vol));
    const volH   = padB * 0.65;
    data.forEach((c, i) => {
      const x   = xOf(i);
      const h   = (c.vol / maxVol) * volH;
      ctx.fillStyle = c.close >= c.open ? 'rgba(38,224,127,0.3)' : 'rgba(232,64,64,0.3)';
      ctx.fillRect(x - candleW / 2, H - padB + 2, candleW, -h);
    });
  }

  function updateIndicators() {
    const data = candleData.slice(-60);
    const closes = data.map(c => c.close);

    // RSI (simplified)
    function calcRSI(prices, period = 14) {
      let gains = 0, losses = 0;
      for (let i = 1; i <= period; i++) {
        const diff = prices[prices.length - i] - prices[prices.length - i - 1];
        if (diff > 0) gains += diff; else losses -= diff;
      }
      const rs = gains / (losses || 1);
      return 100 - (100 / (1 + rs));
    }

    const rsi  = calcRSI(closes).toFixed(1);
    const last  = closes[closes.length - 1];
    const prev  = closes[closes.length - 2];
    const macd  = ((last - prev) * 1.4).toFixed(2);
    const ma20  = (closes.slice(-20).reduce((a, b) => a + b, 0) / 20).toFixed(2);
    const ma50  = (closes.slice(-50).reduce((a, b) => a + b, 0) / 50).toFixed(2);
    const support = (Math.min(...data.slice(-20).map(c => c.low))).toFixed(2);
    const resist  = (Math.max(...data.slice(-20).map(c => c.high))).toFixed(2);

    const fields = {
      'ind-rsi':       rsi,
      'ind-macd':      macd,
      'ind-ma20':      '$' + fmt(parseFloat(ma20)),
      'ind-ma50':      '$' + fmt(parseFloat(ma50)),
      'ind-support':   '$' + fmt(parseFloat(support)),
      'ind-resist':    '$' + fmt(parseFloat(resist)),
    };

    const colors = {
      'ind-rsi':  parseFloat(rsi) > 70 ? 'var(--red)' : parseFloat(rsi) < 30 ? 'var(--green)' : 'var(--text-primary)',
      'ind-macd': parseFloat(macd) > 0 ? 'var(--green)' : 'var(--red)',
    };

    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) { el.textContent = val; if (colors[id]) el.style.color = colors[id]; }
    });
  }

  function renderPatternList() {
    const container = document.getElementById('pattern-list');
    if (!container) return;

    container.innerHTML = DEMO.patterns.map(p => `
      <div class="info-row" style="cursor:pointer;" onclick="Market.showPatternDetail('${p.name}')">
        <div>
          <div style="font-size:.86rem;font-weight:600;">${p.name}</div>
          <div style="font-size:.74rem;color:var(--text-muted);">${p.timeframe} • ${p.reliability}% reliability</div>
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
          ${p.found
            ? `<span class="badge ${p.type === 'bullish' ? 'badge-green' : p.type === 'bearish' ? 'badge-red' : 'badge-blue'}">Detected</span>`
            : `<span class="badge badge-grey">Not found</span>`}
        </div>
      </div>`).join('');
  }

  function showPatternDetail(name) {
    const p = DEMO.patterns.find(x => x.name === name);
    if (!p) return;

    const descriptions = {
      'Bullish Engulfing': 'A two-candle reversal pattern where a larger bullish candle completely engulfs the previous bearish candle. Indicates strong buying pressure overcoming sellers.',
      'Doji':              'A candle where open and close prices are nearly equal, forming a cross shape. Signals indecision and potential trend reversal.',
      'Hammer':            'A bullish reversal candle with a small body at the top and a long lower shadow. Suggests sellers pushed prices lower but buyers recovered strongly.',
      'Inverted Hammer':   'Similar to Hammer but the long shadow is above the body. Can signal a bullish reversal when found at the bottom of a downtrend.',
      'Morning Star':      'A three-candle bullish reversal pattern: large bearish candle, small-bodied candle (gap), then large bullish candle. Strong reversal signal.',
      'Shooting Star':     'A bearish reversal pattern with a long upper shadow and small body near the low. Signals that buyers failed to hold gains.',
      'Bearish Engulfing': 'A bearish candle that completely engulfs the previous bullish candle. Indicates sellers have taken control.',
      'Evening Star':      'Three-candle bearish reversal: large bullish candle, small-bodied candle, then large bearish candle. Strong reversal from uptrend.',
      'Three White Soldiers': 'Three consecutive long bullish candles, each opening within the prior body and closing at highs. Very strong bullish continuation signal.',
      'Three Black Crows':    'Three consecutive long bearish candles. Indicates sustained selling pressure and a strong bearish trend.',
    };

    App.showModal({
      title: `📊 ${p.name}`,
      body: `
        <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px;">
          <span class="badge ${p.type === 'bullish' ? 'badge-green' : p.type === 'bearish' ? 'badge-red' : 'badge-blue'}">${p.type.toUpperCase()}</span>
          <span class="badge badge-gold">Reliability: ${p.reliability}%</span>
          <span class="badge badge-grey">Timeframe: ${p.timeframe}</span>
          ${p.found ? '<span class="badge badge-blue">Currently Detected</span>' : ''}
        </div>
        <p style="color:var(--text-secondary);font-size:.9rem;line-height:1.7;">${descriptions[p.name] || 'Pattern description not available.'}</p>
        <div class="info-row mt-16"><span class="info-row-label">Pattern Type</span><span class="info-row-value">${p.type.charAt(0).toUpperCase() + p.type.slice(1)}</span></div>
        <div class="info-row"><span class="info-row-label">Historical Reliability</span><span class="info-row-value text-gold">${p.reliability}%</span></div>
        <div class="info-row"><span class="info-row-label">Best Timeframe</span><span class="info-row-value">${p.timeframe}</span></div>
        <div class="demo-badge mt-16">📊 AI pattern detection — Simulated analysis</div>`,
      confirmText: 'Close',
      confirmClass: 'btn-outline',
    });
  }

  function initCandlestick() {
    // Symbol selector
    const symSel = document.getElementById('candle-symbol-select');
    if (symSel) {
      symSel.innerHTML = DEMO.prices.map(p =>
        `<option value="${p.symbol}" ${p.symbol === candleSymbol ? 'selected' : ''}>${p.symbol}/USDT</option>`
      ).join('');
      symSel.addEventListener('change', () => {
        candleSymbol = symSel.value;
        candleData = DEMO.generateCandles(80);
        updateCandlePriceHeader();
        setTimeout(() => { drawCandleChart(); updateIndicators(); }, 50);
      });
    }

    // Timeframe buttons
    document.querySelectorAll('.timeframe-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.timeframe-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        candleTimeframe = btn.dataset.tf;
        candleData = DEMO.generateCandles(80);
        setTimeout(() => { drawCandleChart(); updateIndicators(); }, 50);
        remountTradingViewIfOpen();
      });
    });

    // ── TradingView official embed controls ─────────────────
    initTradingViewEmbedControls();

    updateCandlePriceHeader();
    renderPatternList();
    setTimeout(() => { drawCandleChart(); updateIndicators(); }, 100);

    window.addEventListener('resize', drawCandleChart);
  }

  /* ── TradingView embed (official keyless widgets) ─────────── */
  let tvEmbedAllowed = true;   // backend-configurable via Settings → API Keys
  let tvEmbedOpen    = false;

  async function initTradingViewEmbedControls() {
    // Respect the saved configuration (falls back to enabled when offline).
    const status = await TradingViewAPI.getStatus();
    if (status && status.embed_enabled === false) tvEmbedAllowed = false;

    const openBtn  = document.getElementById('tv-open-btn');
    const closeBtn = document.getElementById('tv-close-btn');
    if (openBtn) {
      openBtn.addEventListener('click', openTradingViewEmbed);
      if (!tvEmbedAllowed) {
        openBtn.disabled = true;
        openBtn.title = 'TradingView embeds are disabled in Settings → API Keys & Integrations.';
      }
    }
    if (closeBtn) closeBtn.addEventListener('click', closeTradingViewEmbed);
  }

  async function openTradingViewEmbed() {
    if (!tvEmbedAllowed) {
      App.toast('info', 'Embeds Disabled',
        'Enable TradingView charts under Settings → API Keys & Integrations → Market Analysis Providers.');
      return;
    }
    const loaded = await ensureTradingViewScript();
    const wrap = document.getElementById('tv-chart-wrap');
    const canvas = document.getElementById('candlestick-canvas');
    if (!loaded || !wrap) {
      App.toast('error', 'TradingView Unavailable',
        'Official widget script could not be loaded. Showing the EISHERT chart instead.');
      return;
    }
    tvEmbedOpen = true;
    wrap.style.display = 'block';
    if (canvas) canvas.style.display = 'none';
    mountTradingViewWidget('tv-chart-container', candleSymbol, candleTimeframe);
  }

  function closeTradingViewEmbed() {
    tvEmbedOpen = false;
    const wrap = document.getElementById('tv-chart-wrap');
    const canvas = document.getElementById('candlestick-canvas');
    if (wrap) wrap.style.display = 'none';
    if (canvas) canvas.style.display = 'block';
    drawCandleChart();
  }

  function remountTradingViewIfOpen() {
    if (!tvEmbedOpen) return;
    mountTradingViewWidget('tv-chart-container', candleSymbol, candleTimeframe);
  }

  function updateCandlePriceHeader() {
    const p = DEMO.prices.find(x => x.symbol === candleSymbol);
    if (!p) return;
    const priceEl  = document.getElementById('candle-price-big');
    const changeEl = document.getElementById('candle-price-change');
    if (priceEl)  priceEl.textContent = '$' + fmt(p.price);
    if (changeEl) {
      changeEl.textContent = `${p.change >= 0 ? '+' : ''}${p.change.toFixed(2)}%`;
      changeEl.className = `stat-change ${p.change >= 0 ? 'up' : 'down'}`;
    }

    const sym = document.getElementById('candle-symbol-label');
    if (sym) sym.textContent = `${candleSymbol}/USDT`;
  }

  /* ── Page init dispatcher ────────────────────────────────── */
  function init(page) {
    if (page === 'market-scanner') initScanner();
    if (page === 'candlestick')    initCandlestick();
  }

  return { init, showPatternDetail, refreshScanner: loadLiveTickers };

})();
