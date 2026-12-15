/* ============================================================
   EISHERT BOT — dashboard.js
   Dashboard page: stats, bot controls, charts, activity feed
   ============================================================ */

const Dashboard = (() => {

  let botState = DEMO.bot.status; // 'running' | 'stopped'
  let equityChartCtx = null;

  /* ── Helpers ─────────────────────────────────────────────── */
  function fmt(n, dec = 2) {
    return n?.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) ?? '—';
  }

  function fmtUSD(n) {
    return '$' + fmt(n);
  }

  function pnlClass(n) {
    return n >= 0 ? 'text-green' : 'text-red';
  }

  function pnlSign(n) {
    return n >= 0 ? '+' : '';
  }

  /* ── Bot controls ────────────────────────────────────────── */
  function startBot() {
    // Try backend first; fall back to demo state
    BotAPI.start().then(result => {
      if (result && result.success) {
        botState = 'running';
        DEMO.bot.status = 'running';
        const mode = (result.mode || 'paper').toUpperCase();
        App.toast('success', 'Bot Started', `EISHERT BOT is now running in ${mode} mode.`);
      } else {
        // Demo fallback
        botState = 'running';
        DEMO.bot.status = 'running';
        App.toast('success', 'Bot Started (Demo)', 'Running with simulated data.');
      }
      updateBotStatus();
      App.addActivity('Bot started — AI Autonomous mode activated.', 'green');
      App.updateTopbarBotPill('running');
    });
  }

  function stopBot() {
    // Backend-enforced STOP — this hits the real endpoint, not just the UI
    BotAPI.stop('User triggered stop from dashboard.').then(result => {
      if (result) {
        App.toast('warning', 'Bot Stopped',
          'Automated trading stopped. Existing positions remain under risk management rules.');
      } else {
        App.toast('warning', 'Bot Stopped (Demo)',
          'Automated trading paused. Open positions remain active under risk rules.');
      }
      botState = 'stopped';
      DEMO.bot.status = 'stopped';
      updateBotStatus();
      App.addActivity('Bot stopped — existing positions continue under risk management.', 'red');
      App.updateTopbarBotPill('stopped');
    });
  }

  function updateBotStatus() {
    // Update control bar
    const statusEl   = document.getElementById('dash-bot-status-text');
    const startBtn   = document.getElementById('btn-start-bot');
    const stopBtn    = document.getElementById('btn-stop-bot');
    const statusCard = document.getElementById('dash-bot-status-card');

    if (botState === 'running') {
      if (statusEl)   statusEl.innerHTML = '<span class="badge badge-green">🟢 RUNNING</span>';
      if (startBtn)   startBtn.style.display = 'none';
      if (stopBtn)    stopBtn.style.display  = 'flex';
      if (statusCard) statusCard.style.borderColor = 'var(--green)';
    } else {
      if (statusEl)   statusEl.innerHTML = '<span class="badge badge-red">🔴 STOPPED</span>';
      if (startBtn)   startBtn.style.display = 'flex';
      if (stopBtn)    stopBtn.style.display  = 'none';
      if (statusCard) statusCard.style.borderColor = 'var(--red)';
    }
  }

  /* ── Render account stats ────────────────────────────────── */
  function renderAccountStats() {
    const a = DEMO.account;
    const fields = {
      'dash-equity':     fmtUSD(a.equity),
      'dash-available':  fmtUSD(a.available),
      'dash-invested':   fmtUSD(a.invested),
      'dash-locked':     fmtUSD(a.locked),
      'dash-profit':     fmtUSD(a.totalProfit),
      'dash-loss':       fmtUSD(Math.abs(a.totalLoss)),
      'dash-net-pnl':    pnlSign(a.netPnL) + fmtUSD(Math.abs(a.netPnL)),
      'dash-unrealised': pnlSign(a.unrealisedPnL) + fmtUSD(Math.abs(a.unrealisedPnL)),
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });

    const netEl = document.getElementById('dash-net-pnl');
    if (netEl) netEl.className = `stat-value ${pnlClass(a.netPnL)}`;
  }

  /* ── Render trading overview ─────────────────────────────── */
  function renderTradingOverview() {
    const b = DEMO.bot;
    const fields = {
      'dash-trades-today':  b.tradesToday,
      'dash-win-today':     b.winToday,
      'dash-loss-today':    b.lossToday,
      'dash-win-rate':      b.winRate.toFixed(1) + '%',
      'dash-active-pos':    b.activePositions,
      'dash-max-trades':    b.maxTradesPerDay,
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });

    // Win rate progress bar
    const bar = document.getElementById('win-rate-bar');
    if (bar) bar.style.width = b.winRate + '%';
  }

  /* ── Render market overview ──────────────────────────────── */
  function renderMarketOverview() {
    const container = document.getElementById('dash-market-prices');
    if (!container) return;

    const top5 = DEMO.prices.slice(0, 5);
    container.innerHTML = top5.map(p => `
      <div class="market-price-row" style="justify-content:space-between; padding:10px 0; border-bottom:1px solid var(--border);">
        <div style="display:flex; align-items:center; gap:10px;">
          <div class="coin-icon coin-${p.symbol}">${p.symbol.slice(0,1)}</div>
          <div>
            <div style="font-weight:600; font-size:.9rem;">${p.symbol}/USDT</div>
            <div style="font-size:.76rem; color:var(--text-muted);">${p.name}</div>
          </div>
        </div>
        <div style="text-align:right;">
          <div class="market-price-value">${fmtUSD(p.price)}</div>
          <div class="stat-change ${p.change >= 0 ? 'up' : 'down'}">
            ${p.change >= 0 ? '▲' : '▼'} ${Math.abs(p.change).toFixed(2)}%
          </div>
        </div>
      </div>`).join('');
  }

  /* ── Render AI overview ──────────────────────────────────── */
  function renderAIOverview() {
    const b = DEMO.bot;
    const fields = {
      'dash-ai-status':       b.analysisStatus,
      'dash-ai-research':     b.researchStatus,
      'dash-ai-last-update':  b.lastResearch,
      'dash-ai-next':         b.nextResearch,
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });

    const signalEl = document.getElementById('dash-ai-signal');
    if (signalEl) {
      signalEl.innerHTML = `<span class="signal-badge signal-${b.currentSignal}">${b.currentSignal}</span>`;
    }
  }

  /* ── Render recent trades ────────────────────────────────── */
  function renderRecentTrades() {
    const tbody = document.getElementById('dash-recent-trades');
    if (!tbody) return;

    const recent = DEMO.trades.slice(0, 5);
    tbody.innerHTML = recent.map(t => {
      const pnlText = t.pnl != null
        ? `<span class="${pnlClass(t.pnl)}">${pnlSign(t.pnl)}${fmtUSD(Math.abs(t.pnl))}</span>`
        : `<span class="badge badge-blue">Open</span>`;
      return `
        <tr>
          <td class="cell-primary">${t.coin}</td>
          <td><span class="badge ${t.type === 'BUY' ? 'badge-green' : 'badge-red'}">${t.type}</span></td>
          <td>${fmtUSD(t.entry)}</td>
          <td>${pnlText}</td>
          <td><span class="badge badge-grey">${t.mode}</span></td>
          <td class="text-muted">${t.date}</td>
        </tr>`;
    }).join('');
  }

  /* ── Equity Chart ────────────────────────────────────────── */
  function drawEquityChart() {
    const canvas = document.getElementById('equity-chart');
    if (!canvas) return;

    const ctx   = canvas.getContext('2d');
    const data  = DEMO.equityHistory;
    const W     = canvas.offsetWidth;
    const H     = canvas.offsetHeight || 160;
    canvas.width  = W;
    canvas.height = H;

    const min  = Math.min(...data) * 0.995;
    const max  = Math.max(...data) * 1.005;
    const padX = 10, padY = 10;
    const plotW = W - padX * 2;
    const plotH = H - padY * 2;

    const xStep = plotW / (data.length - 1);
    const yScale = plotH / (max - min);

    const getX = i => padX + i * xStep;
    const getY = v => padY + plotH - (v - min) * yScale;

    // Gradient fill
    const grad = ctx.createLinearGradient(0, padY, 0, H);
    grad.addColorStop(0, 'rgba(244,196,48,0.25)');
    grad.addColorStop(1, 'rgba(244,196,48,0.0)');

    ctx.clearRect(0, 0, W, H);

    // Fill area
    ctx.beginPath();
    ctx.moveTo(getX(0), getY(data[0]));
    data.forEach((v, i) => ctx.lineTo(getX(i), getY(v)));
    ctx.lineTo(getX(data.length - 1), H);
    ctx.lineTo(getX(0), H);
    ctx.closePath();
    ctx.fillStyle = grad;
    ctx.fill();

    // Line
    ctx.beginPath();
    ctx.moveTo(getX(0), getY(data[0]));
    data.forEach((v, i) => ctx.lineTo(getX(i), getY(v)));
    ctx.strokeStyle = '#F4C430';
    ctx.lineWidth   = 2;
    ctx.lineJoin    = 'round';
    ctx.stroke();

    // End dot
    ctx.beginPath();
    ctx.arc(getX(data.length - 1), getY(data[data.length - 1]), 4, 0, Math.PI * 2);
    ctx.fillStyle = '#F4C430';
    ctx.fill();
  }

  /* ── P&L bar chart ───────────────────────────────────────── */
  function drawPnLChart() {
    const canvas = document.getElementById('pnl-chart');
    if (!canvas) return;

    const ctx  = canvas.getContext('2d');
    const data = DEMO.monthlyPnL;
    const W    = canvas.offsetWidth;
    const H    = canvas.offsetHeight || 140;
    canvas.width  = W;
    canvas.height = H;

    ctx.clearRect(0, 0, W, H);

    const barW    = (W / data.length) * 0.6;
    const barGap  = (W / data.length) * 0.4;
    const maxVal  = Math.max(...data.map(d => Math.max(d.profit, Math.abs(d.loss))));
    const scale   = (H - 30) / maxVal;
    const midY    = H - 24;

    data.forEach((d, i) => {
      const x = i * (W / data.length) + barGap / 2;
      const profitH = d.profit * scale;
      const lossH   = Math.abs(d.loss) * scale;

      // Profit bar (green)
      ctx.fillStyle = 'rgba(38,224,127,0.75)';
      ctx.beginPath();
      ctx.roundRect?.(x, midY - profitH, barW * 0.48, profitH, [3, 3, 0, 0]);
      ctx.fill();

      // Loss bar (red)
      ctx.fillStyle = 'rgba(232,64,64,0.75)';
      ctx.beginPath();
      ctx.roundRect?.(x + barW * 0.52, midY - lossH, barW * 0.48, lossH, [3, 3, 0, 0]);
      ctx.fill();

      // Month label
      ctx.fillStyle = 'rgba(138,155,181,0.8)';
      ctx.font = '10px Segoe UI, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(d.month, x + barW / 2, H - 6);
    });

    // Zero line
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(255,255,255,0.1)';
    ctx.lineWidth = 1;
    ctx.moveTo(0, midY);
    ctx.lineTo(W, midY);
    ctx.stroke();
  }

  /* ── Activity feed ───────────────────────────────────────── */
  function renderActivityFeed() {
    const feed = document.getElementById('dash-activity-feed');
    if (!feed) return;

    const items = [
      { text: 'Bought 0.26 ETH at $3,312.40 — AI Trade', color: 'green', time: '2 mins ago' },
      { text: 'Research completed: ETH/USDT — BUY signal confirmed', color: 'gold', time: '14 mins ago' },
      { text: 'Risk check passed — exposure within limits', color: 'green', time: '30 mins ago' },
      { text: 'XRP/USDT trade rejected — risk threshold exceeded', color: 'red', time: '1 hr ago' },
      { text: 'Take-profit triggered on BNB/USDT — +$23.55', color: 'green', time: '3 hrs ago' },
      { text: 'Bot started — AI Autonomous mode', color: 'gold', time: '8 hrs ago' },
    ];

    feed.innerHTML = items.map(item => `
      <div class="activity-item">
        <div class="activity-dot ${item.color}"></div>
        <div class="activity-content">
          <div class="activity-text">${item.text}</div>
          <div class="activity-time">${item.time}</div>
        </div>
      </div>`).join('');
  }

  /* ── Init ────────────────────────────────────────────────── */
  function init() {
    renderAccountStats();
    renderTradingOverview();
    renderMarketOverview();
    renderAIOverview();
    renderRecentTrades();
    renderActivityFeed();

    setTimeout(() => {
      drawEquityChart();
      drawPnLChart();
    }, 100);

    // ── Load live data from backend (with demo fallback) ──────
    _loadLiveData();

    // Bot control buttons
    const startBtn = document.getElementById('btn-start-bot');
    const stopBtn  = document.getElementById('btn-stop-bot');

    if (startBtn) {
      startBtn.addEventListener('click', () => {
        App.showModal({
          title: '▶ Start EISHERT BOT',
          body: `<p>Starting the bot will enable AI Autonomous trading in <strong>${DEMO.bot.mode}</strong> mode.</p>
                 <p class="mt-8" style="color:var(--text-muted); font-size:.84rem;">Maximum <strong>${DEMO.bot.maxTradesPerDay} trades/day</strong>. The AI only enters trades that pass all research, strategy and risk checks.</p>
                 ${isApiAvailable() ? '' : '<div class="demo-badge mt-16">⚡ Demo Mode — Backend offline</div>'}`,
          confirmText: 'Start Bot',
          confirmClass: 'btn-success',
          onConfirm: startBot,
        });
      });
    }

    if (stopBtn) {
      stopBtn.addEventListener('click', () => {
        App.showModal({
          title: '⏹ Stop EISHERT BOT',
          body: `<p>Stopping the bot will immediately prevent new automated trade entries.</p>
                 <p class="mt-8" style="color:var(--gold); font-size:.84rem;">⚠️ Existing open positions will <strong>not</strong> be closed. They will continue following their configured stop-loss and take-profit rules.</p>
                 ${isApiAvailable() ? '<p class="mt-8" style="color:var(--green);font-size:.84rem;">✓ This stop command is enforced by the backend.</p>' : ''}`,
          confirmText: 'Stop Bot',
          confirmClass: 'btn-danger',
          onConfirm: stopBot,
        });
      });
    }

    updateBotStatus();

    // Redraw charts on resize
    window.addEventListener('resize', () => {
      drawEquityChart();
      drawPnLChart();
    });
  }

  async function _loadLiveData() {
    // Balance
    const balance = await ExchangeAPI.getBalance();
    if (balance && balance.total_equity != null) {
      DEMO.account.equity    = balance.total_equity;
      DEMO.account.available = balance.available_balance;
      DEMO.account.invested  = balance.total_equity - balance.available_balance;
      DEMO.account.locked    = balance.locked_balance || 0;
      renderAccountStats();
      // Show connection mode
      const modeEl = document.getElementById('dash-connection-mode');
      if (modeEl) {
        modeEl.textContent = balance.is_stale
          ? '⚠ Stale data'
          : balance.is_testnet
            ? '📡 Testnet'
            : '🔴 Live';
      }
    }

    // Bot status
    const botStatus = await BotAPI.getStatus();
    if (botStatus) {
      botState = botStatus.bot_status;
      DEMO.bot.status         = botStatus.bot_status;
      DEMO.bot.maxTradesPerDay = botStatus.max_trades_per_day || 5;
      DEMO.bot.mode           = botStatus.mode || 'paper';
      updateBotStatus();
    }

    // Daily risk tracking
    const riskStatus = await RiskAPI.getDailyStatus();
    if (riskStatus) {
      DEMO.bot.tradesToday = riskStatus.trades_today;
      DEMO.bot.winToday    = riskStatus.wins_today;
      DEMO.bot.lossToday   = riskStatus.losses_today;
      renderTradingOverview();
    }

    // Open positions (unrealised P&L)
    const pnlData = await TradingAPI.getUnrealisedPnl();
    if (pnlData) {
      DEMO.account.unrealisedPnL = pnlData.total_unrealised_pnl || 0;
      DEMO.bot.activePositions   = pnlData.position_count || 0;
      renderAccountStats();
    }

    // Realised P&L (all-time)
    const perf = await TradingAPI.getPerformance('all');
    if (perf) {
      DEMO.account.totalProfit   = perf.total_realised_profit || 0;
      DEMO.account.totalLoss     = -(Math.abs(perf.total_realised_loss || 0));
      DEMO.account.netPnL        = perf.net_pnl_after_fees || 0;
      DEMO.account.tradingFeesPaid = perf.total_fees || 0;
      renderAccountStats();
    }

    // Recent trades for the table
    const histData = await TradingAPI.getHistory(10);
    if (histData && histData.trades && histData.trades.length > 0) {
      // Map backend trades to DEMO format
      DEMO.trades = histData.trades.map(t => ({
        id: t.id.slice(-8).toUpperCase(),
        coin: t.symbol,
        type: t.side,
        mode: t.source === 'ai_auto' ? 'AI' : 'Manual',
        entry: t.entry_price,
        exit: t.exit_price,
        amount: t.quantity,
        fees: t.total_fees,
        pnl: t.realised_pnl,
        date: (t.closed_at || t.opened_at || '').slice(0, 10),
        status: t.status === 'open' ? 'Open' : 'Closed',
      }));
      renderRecentTrades();
    }

    // Market tickers
    const tickers = await ExchangeAPI.getAllTickers();
    if (tickers && tickers.tickers && tickers.tickers.length > 0) {
      // Update demo prices with live data for key pairs
      const tickerMap = {};
      tickers.tickers.forEach(t => { tickerMap[t.symbol] = t; });
      DEMO.prices = DEMO.prices.map(p => {
        const sym = p.symbol + 'USDT';
        const live = tickerMap[sym];
        if (live) {
          return { ...p, price: live.last_price, change: live.change_24h, volume: live.turnover_24h.toFixed(1) + 'M' };
        }
        return p;
      });
      renderMarketOverview();
    }

    // Notifications badge
    const notifs = await NotificationsAPI.getAll(true);
    if (notifs) {
      const badge = document.getElementById('notif-badge');
      if (badge) badge.textContent = notifs.unread_count || 0;
    }
  }

  /* ── Expose addActivity for other modules ────────────────── */
  function addActivity(text, color = 'gold') {
    const feed = document.getElementById('dash-activity-feed');
    if (!feed) return;
    const item = document.createElement('div');
    item.className = 'activity-item';
    item.innerHTML = `
      <div class="activity-dot ${color}"></div>
      <div class="activity-content">
        <div class="activity-text">${text}</div>
        <div class="activity-time">Just now</div>
      </div>`;
    feed.prepend(item);
    // Keep max 10 items
    while (feed.children.length > 10) feed.removeChild(feed.lastChild);
  }

  return { init, addActivity, startBot, stopBot };

})();
