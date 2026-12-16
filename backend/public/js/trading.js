/* ============================================================
   EISHERT BOT — trading.js
   AI Trading page + Manual Trading page
   ⚠ SIMULATED — No real orders placed
   ============================================================ */

const Trading = (() => {

  /* ── Formatters ──────────────────────────────────────────── */
  const fmt  = (n, d = 2) => n?.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }) ?? '—';
  const fmtU = n => '$' + fmt(n);
  const pnlClass = n => n >= 0 ? 'text-green' : 'text-red';

  /* ══════════════════════════════════════════════════════════
     AI TRADING
  ══════════════════════════════════════════════════════════ */

  function renderAIStatus() {
    const b = DEMO.bot;
    const els = {
      'ai-bot-status':    b.status === 'running'
        ? '<span class="badge badge-green pulse-wrap">🟢 Running</span>'
        : '<span class="badge badge-red">🔴 Stopped</span>',
      'ai-exchange':      b.exchange,
      'ai-market':        b.market,
      'ai-mode':          b.mode,
      'ai-max-trades':    b.maxTradesPerDay + ' / day',
      'ai-trades-today':  b.tradesToday,
      'ai-win-today':     b.winToday,
      'ai-loss-today':    b.lossToday,
      'ai-win-rate':      b.winRate.toFixed(1) + '%',
      'ai-last-research': b.lastResearch,
      'ai-next-research': b.nextResearch,
      'ai-analysis-status': b.analysisStatus,
    };
    Object.entries(els).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.innerHTML = val;
    });

    // Available balance
    const balEl = document.getElementById('ai-available-balance');
    if (balEl) balEl.textContent = fmtU(DEMO.account.available);
  }

  function renderAIDecisions() {
    const container = document.getElementById('ai-decisions-list');
    if (!container) return;

    container.innerHTML = DEMO.aiDecisions.map((d, i) => {
      const isActive = d.status === 'active';
      const isRejected = d.status === 'rejected';

      const techBar = `
        <div style="margin-top:8px;">
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
            <span style="font-size:.74rem;color:var(--text-muted);">Technical</span>
            <span style="font-size:.74rem;font-weight:700;color:var(--text-primary);">${d.technicalScore}/100</span>
          </div>
          <div class="progress-bar"><div class="progress-fill ${d.technicalScore >= 60 ? 'green' : 'red'}" style="width:${d.technicalScore}%"></div></div>
        </div>
        <div style="margin-top:6px;">
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
            <span style="font-size:.74rem;color:var(--text-muted);">Fundamental</span>
            <span style="font-size:.74rem;font-weight:700;color:var(--text-primary);">${d.fundamentalScore}/100</span>
          </div>
          <div class="progress-bar"><div class="progress-fill ${d.fundamentalScore >= 60 ? 'green' : 'red'}" style="width:${d.fundamentalScore}%"></div></div>
        </div>`;

      const details = isActive ? `
        <div class="analysis-grid">
          <div class="analysis-cell">
            <div class="analysis-cell-label">Entry Zone</div>
            <div class="analysis-cell-value text-gold">${d.entry}</div>
          </div>
          <div class="analysis-cell">
            <div class="analysis-cell-label">Stop-Loss</div>
            <div class="analysis-cell-value text-red">${d.stopLoss}</div>
          </div>
          <div class="analysis-cell">
            <div class="analysis-cell-label">Take-Profit</div>
            <div class="analysis-cell-value text-green">${d.takeProfit}</div>
          </div>
          <div class="analysis-cell">
            <div class="analysis-cell-label">Position Size</div>
            <div class="analysis-cell-value">${d.positionSize}</div>
          </div>
          <div class="analysis-cell">
            <div class="analysis-cell-label">Risk/Reward</div>
            <div class="analysis-cell-value text-green">${d.riskReward}</div>
          </div>
          <div class="analysis-cell">
            <div class="analysis-cell-label">Est. Fees</div>
            <div class="analysis-cell-value text-muted">${d.fees}</div>
          </div>
        </div>` : '';

      return `
        <div class="ai-decision-card ${isActive ? 'active-decision' : ''}">
          <div class="ai-decision-header">
            <div class="coin-icon coin-${d.coin.split('/')[0]}">${d.coin[0]}</div>
            <div class="ai-decision-coin">${d.coin}</div>
            <span class="signal-badge signal-${d.signal}">${d.signal}</span>
            <span class="badge ${isRejected ? 'badge-grey' : 'badge-blue'}" style="margin-left:auto;font-size:.72rem;">${d.riskScore} Risk</span>
            <span style="font-size:.76rem;color:var(--text-muted);margin-left:8px;">${d.timestamp}</span>
          </div>
          <div class="ai-decision-explanation">${d.explanation}</div>
          ${details}
          ${techBar}
        </div>`;
    }).join('');
  }

  function renderResearchActivity() {
    const container = document.getElementById('ai-research-feed');
    if (!container) return;

    const statusColors = { Complete: 'green', 'In Progress': 'gold', Flagged: 'red' };
    const stars = q => q > 0 ? '★'.repeat(q) + '☆'.repeat(5 - q) : '—';

    container.innerHTML = DEMO.researchFeed.map(r => `
      <div class="research-item">
        <div class="research-icon">🔬</div>
        <div class="research-body">
          <div class="research-title">
            <span class="coin-icon coin-${r.coin}" style="width:20px;height:20px;font-size:.65rem;display:inline-flex;">${r.coin[0]}</span>
            &nbsp;${r.category}
            <span class="badge badge-${statusColors[r.status] || 'grey'}" style="margin-left:8px;font-size:.7rem;">${r.status}</span>
          </div>
          <div class="research-summary">${r.summary}</div>
          <div style="display:flex;gap:12px;margin-top:5px;flex-wrap:wrap;">
            ${r.quality > 0 ? `<div class="evidence-bar"><span class="evidence-stars">${stars(r.quality)}</span><span class="evidence-label">Evidence quality</span></div>` : ''}
            <span style="font-size:.74rem;color:var(--text-muted);">📡 ${r.source}</span>
            <span style="font-size:.74rem;color:var(--text-muted);">🕐 ${r.date}</span>
          </div>
        </div>
      </div>`).join('');
  }

  function initAITrading() {
    renderAIStatus();
    renderAIDecisions();
    renderResearchActivity();

    // Strategy selector
    const stratEl = document.getElementById('ai-active-strategy');
    if (stratEl) {
      const active = DEMO.strategies.find(s => s.active);
      if (active) stratEl.textContent = active.name;
    }

    // ── Load live data from the backend ──────────────────────
    loadLiveAITrading();
  }

  async function loadLiveAITrading() {
    // Bot status + trading config
    const status = await BotAPI.getStatus();
    if (status) {
      DEMO.bot.status       = status.bot_status;
      DEMO.bot.mode         = status.mode;
      DEMO.bot.maxTradesPerDay = status.max_trades_per_day || 5;
      renderAIStatus();
    }

    // Daily risk tracking
    const daily = await RiskAPI.getDailyStatus();
    if (daily) {
      DEMO.bot.tradesToday = daily.trades_today;
      DEMO.bot.winToday    = daily.wins_today;
      DEMO.bot.lossToday   = daily.losses_today;
      renderAIStatus();
    }

    // Realised research reports → research activity feed
    const reports = await AIAPI.getReports();
    if (reports && reports.reports && reports.reports.length > 0) {
      const feedEl = document.getElementById('ai-research-feed');
      if (feedEl) {
        feedEl.innerHTML = reports.reports.slice(0, 8).map(r => {
          const badge = {
            BUY_CANDIDATE: 'badge-green', SELL_CANDIDATE: 'badge-red',
            HOLD: 'badge-blue', WAIT: 'badge-gold', REJECT: 'badge-grey',
          }[r.final_assessment] || 'badge-grey';
          return `
            <div class="research-item">
              <div class="research-item-header">
                <span class="badge ${badge}">${r.final_assessment || 'N/A'}</span>
                <span class="text-muted" style="font-size:.74rem;">${r.symbol} · ${new Date(r.research_date).toLocaleString()}</span>
              </div>
              <div class="research-item-summary">${r.ai_explanation || 'Research completed.'}</div>
            </div>`;
        }).join('');
      }
    }
  }

  /* ══════════════════════════════════════════════════════════
     MANUAL TRADING
  ══════════════════════════════════════════════════════════ */

  let manualSide    = 'buy';   // 'buy' | 'sell'
  let manualOrderType = 'market'; // 'market' | 'limit'
  let selectedCoin  = 'BTC';

  function getSelectedPrice() {
    const p = DEMO.prices.find(x => x.symbol === selectedCoin);
    return p ? p.price : 0;
  }

  function updateOrderSummary() {
    const amtEl   = document.getElementById('manual-amount');
    const priceEl = document.getElementById('manual-limit-price');
    const price   = manualOrderType === 'market'
      ? getSelectedPrice()
      : parseFloat(priceEl?.value || 0) || getSelectedPrice();
    const amount  = parseFloat(amtEl?.value || 0);
    const total   = price * amount;
    const fee     = total * 0.001;  // 0.1% simulated fee

    const fields = {
      'manual-est-total':   fmtU(total),
      'manual-est-fee':     fmtU(fee),
      'manual-net-total':   fmtU(manualSide === 'buy' ? total + fee : total - fee),
      'manual-price-display': fmtU(price),
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });
  }

  function renderCoinSelector() {
    const sel = document.getElementById('manual-coin-select');
    if (!sel) return;
    sel.innerHTML = DEMO.prices.map(p =>
      `<option value="${p.symbol}" ${p.symbol === selectedCoin ? 'selected' : ''}>${p.symbol}/USDT</option>`
    ).join('');

    sel.addEventListener('change', () => {
      selectedCoin = sel.value;
      updateMarketPrice();
      updateOrderSummary();
    });
  }

  function updateMarketPrice() {
    const p = DEMO.prices.find(x => x.symbol === selectedCoin);
    if (!p) return;
    const priceEl  = document.getElementById('manual-current-price');
    const changeEl = document.getElementById('manual-price-change');
    if (priceEl)  priceEl.textContent = fmtU(p.price);
    if (changeEl) {
      changeEl.textContent = `${p.change >= 0 ? '+' : ''}${p.change.toFixed(2)}%`;
      changeEl.className   = `price-display-change ${p.change >= 0 ? 'text-green' : 'text-red'}`;
    }
  }

  function renderRecentManualOrders() {
    const tbody = document.getElementById('manual-orders-tbody');
    if (!tbody) return;

    const manualTrades = DEMO.trades.filter(t => t.mode === 'Manual').slice(0, 6);
    tbody.innerHTML = manualTrades.map(t => {
      const pnlText = t.pnl != null
        ? `<span class="${pnlClass(t.pnl)}">${t.pnl >= 0 ? '+' : ''}${fmtU(Math.abs(t.pnl))}</span>`
        : `<span class="badge badge-blue">Open</span>`;
      return `
        <tr>
          <td class="cell-primary">${t.coin}</td>
          <td><span class="badge ${t.type === 'BUY' ? 'badge-green' : 'badge-red'}">${t.type}</span></td>
          <td>Market</td>
          <td>${fmtU(t.entry)}</td>
          <td>${t.amount}</td>
          <td>${pnlText}</td>
          <td class="text-muted">${t.date}</td>
          <td><span class="badge ${t.status === 'Open' ? 'badge-blue' : 'badge-grey'}">${t.status}</span></td>
        </tr>`;
    }).join('');
  }

  function submitManualOrder() {
    const amtEl = document.getElementById('manual-amount');
    const priceEl = document.getElementById('manual-limit-price');
    const amount = parseFloat(amtEl?.value || 0);
    const limitPrice = manualOrderType === 'limit' ? parseFloat(priceEl?.value || 0) : null;

    if (!amount || amount <= 0) {
      App.toast('error', 'Invalid Amount', 'Please enter a valid amount to continue.');
      return;
    }

    const price = limitPrice || getSelectedPrice();
    const total = price * amount;
    const fee   = total * 0.001;

    const orderPayload = {
      symbol: selectedCoin + 'USDT',
      side: manualSide === 'buy' ? 'Buy' : 'Sell',
      order_type: manualOrderType === 'limit' ? 'Limit' : 'Market',
      quantity: amount,
      price: limitPrice,
    };

    App.showModal({
      title: `${manualSide === 'buy' ? '🟢 Confirm Buy' : '🔴 Confirm Sell'} — ${selectedCoin}/USDT`,
      body: `
        <div class="info-row"><span class="info-row-label">Order Type</span><span class="info-row-value">${orderPayload.order_type} ${manualSide === 'buy' ? 'Buy' : 'Sell'}</span></div>
        <div class="info-row"><span class="info-row-label">Pair</span><span class="info-row-value">${selectedCoin}/USDT</span></div>
        <div class="info-row"><span class="info-row-label">Amount</span><span class="info-row-value">${amount} ${selectedCoin}</span></div>
        <div class="info-row"><span class="info-row-label">Price</span><span class="info-row-value">${fmtU(price)}</span></div>
        <div class="info-row"><span class="info-row-label">Total</span><span class="info-row-value text-gold">${fmtU(total)}</span></div>
        <div class="info-row"><span class="info-row-label">Est. Fee (0.1%)</span><span class="info-row-value text-muted">${fmtU(fee)}</span></div>
        <div id="manual-order-warning" class="mt-16" style="font-size:.8rem;"></div>`,
      confirmText: manualSide === 'buy' ? 'Confirm Buy' : 'Confirm Sell',
      confirmClass: manualSide === 'buy' ? 'btn-success' : 'btn-danger',
      onConfirm: async () => {
        // Validate first, then submit — real backend calls
        const validation = await ManualAPI.validate(orderPayload);
        if (validation && validation.valid === false) {
          App.toast('error', 'Order Rejected', validation.errors?.join(' ') || 'Validation failed.');
          return;
        }
        if (validation && validation.warnings?.length) {
          App.toast('warning', 'Risk Warning', validation.warnings[0]);
        }

        const result = await ManualAPI.submit(orderPayload);
        if (result && result.order_id) {
          const fillMsg = result.avg_fill_price
            ? `filled at ${fmtU(result.avg_fill_price)} (${result.mode?.toUpperCase()} mode)`
            : `status: ${result.status}`;
          App.toast('success', 'Order Submitted',
            `${manualSide === 'buy' ? 'Bought' : 'Sold'} ${amount} ${selectedCoin} — ${fillMsg}`);
          App.addActivity(`Manual ${manualSide.toUpperCase()}: ${amount} ${selectedCoin} — ${fillMsg}`, manualSide === 'buy' ? 'green' : 'red');
          loadRecentManualOrders();
          if (amtEl) amtEl.value = '';
          updateOrderSummary();
        } else {
          App.toast('info', 'Demo Mode', 'Backend offline — order not submitted to any exchange.');
        }
      },
    });
  }

  async function loadRecentManualOrders() {
    const data = await TradingAPI.getOrders(10);
    if (!data || !data.orders) return;
    const manualOrders = data.orders.filter(o => o.source === 'manual').slice(0, 6);
    const tbody = document.getElementById('manual-orders-tbody');
    if (!tbody || manualOrders.length === 0) return;

    tbody.innerHTML = manualOrders.map(o => `
      <tr>
        <td class="cell-primary">${o.symbol}</td>
        <td><span class="badge ${o.side === 'Buy' ? 'badge-green' : 'badge-red'}">${o.side.toUpperCase()}</span></td>
        <td>${o.order_type}</td>
        <td>${o.avg_fill_price ? fmtU(o.avg_fill_price) : (o.price ? fmtU(o.price) : '—')}</td>
        <td>${o.quantity}</td>
        <td class="text-muted">${o.trading_fee ? fmtU(o.trading_fee) : '—'}</td>
        <td class="text-muted">${o.created_at ? new Date(o.created_at).toLocaleDateString() : '—'}</td>
        <td><span class="badge ${o.status === 'filled' ? 'badge-green' : o.status === 'submitted' ? 'badge-blue' : 'badge-grey'}">${o.status}</span></td>
      </tr>`).join('');
  }

  function initManualTrading() {
    renderCoinSelector();
    updateMarketPrice();
    updateOrderSummary();
    renderRecentManualOrders();

    // Balance display — try live first
    const balEl = document.getElementById('manual-balance');
    ExchangeAPI.getBalance().then(b => {
      if (b && b.available_balance != null) {
        DEMO.account.available = b.available_balance;
        if (balEl) balEl.textContent = fmtU(b.available_balance);
      } else if (balEl) {
        balEl.textContent = fmtU(DEMO.account.available);
      }
    });

    // Live manual orders from backend
    loadRecentManualOrders();

    // Buy/Sell buttons
    document.querySelectorAll('.buysell-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        manualSide = btn.dataset.side;
        document.querySelectorAll('.buysell-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        const submitBtn = document.getElementById('manual-submit-btn');
        if (submitBtn) {
          submitBtn.className = `order-submit-btn ${manualSide}`;
          submitBtn.textContent = manualSide === 'buy'
            ? `Buy ${selectedCoin}` : `Sell ${selectedCoin}`;
        }
        updateOrderSummary();
      });
    });

    // Order type tabs
    document.querySelectorAll('.order-type-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        manualOrderType = tab.dataset.type;
        document.querySelectorAll('.order-type-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        const limitRow = document.getElementById('limit-price-row');
        if (limitRow) limitRow.style.display = manualOrderType === 'limit' ? 'block' : 'none';
        updateOrderSummary();
      });
    });

    // Amount input
    const amtEl = document.getElementById('manual-amount');
    if (amtEl) amtEl.addEventListener('input', updateOrderSummary);

    // Limit price input
    const limitEl = document.getElementById('manual-limit-price');
    if (limitEl) limitEl.addEventListener('input', updateOrderSummary);

    // Submit
    const submitBtn = document.getElementById('manual-submit-btn');
    if (submitBtn) submitBtn.addEventListener('click', submitManualOrder);

    // Percentage quick-select
    document.querySelectorAll('.pct-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const pct    = parseFloat(btn.dataset.pct) / 100;
        const price  = getSelectedPrice();
        const budget = DEMO.account.available * pct;
        const amt    = price > 0 ? (budget / price).toFixed(6) : 0;
        if (amtEl) { amtEl.value = amt; updateOrderSummary(); }
      });
    });
  }

  /* ══════════════════════════════════════════════════════════
     STRATEGY LABORATORY
  ══════════════════════════════════════════════════════════ */

  function initStrategyLab() {
    const grid = document.getElementById('strategy-grid');
    if (!grid) return;

    grid.innerHTML = DEMO.strategies.map(s => {
      const riskColor = { Low: 'green', Medium: 'gold', 'Medium-High': 'gold', High: 'red' }[s.riskLevel] || 'grey';
      return `
        <div class="strategy-card">
          <div class="strategy-card-header">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <div>
                <div class="strategy-name">${s.name}</div>
                <div class="strategy-desc">${s.description}</div>
              </div>
              ${s.active ? '<span class="badge badge-green">Active</span>' : ''}
            </div>
            <div style="display:flex;gap:8px;margin-top:10px;">
              <span class="badge badge-${riskColor}">${s.riskLevel} Risk</span>
              <span class="badge badge-grey">📊 ${s.totalTrades} trades</span>
              <span class="badge badge-grey">🗓 ${s.backtestPeriod}</span>
            </div>
          </div>
          <div class="strategy-card-body">
            <div class="strategy-metrics">
              <div class="strategy-metric">
                <div class="strategy-metric-value text-green">${s.winRate}%</div>
                <div class="strategy-metric-label">Win Rate</div>
              </div>
              <div class="strategy-metric">
                <div class="strategy-metric-value text-red">${s.maxDrawdown}%</div>
                <div class="strategy-metric-label">Max Drawdown</div>
              </div>
              <div class="strategy-metric">
                <div class="strategy-metric-value text-gold">${s.profitFactor}</div>
                <div class="strategy-metric-label">Profit Factor</div>
              </div>
            </div>
            <div style="margin-top:14px;">
              <div style="font-size:.78rem;font-weight:700;color:var(--text-muted);text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px;">Entry Conditions</div>
              ${s.entryConditions.map(c => `<div style="font-size:.82rem;color:var(--text-secondary);padding:4px 0;border-bottom:1px solid var(--border);">✅ ${c}</div>`).join('')}
            </div>
            <div style="margin-top:12px;">
              <div style="font-size:.78rem;font-weight:700;color:var(--text-muted);text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px;">Exit Conditions</div>
              ${s.exitConditions.map(c => `<div style="font-size:.82rem;color:var(--text-secondary);padding:4px 0;border-bottom:1px solid var(--border);">🔴 ${c}</div>`).join('')}
            </div>
            <div class="demo-badge mt-16">📊 Backtested — Historical results, not guaranteed future performance</div>
          </div>
        </div>`;
    }).join('');
  }

  /* ── Page init dispatcher ────────────────────────────────── */
  function init(page) {
    if (page === 'ai-trading')     initAITrading();
    if (page === 'manual-trading') initManualTrading();
    if (page === 'strategy-lab')   initStrategyLab();
  }

  return { init };

})();
