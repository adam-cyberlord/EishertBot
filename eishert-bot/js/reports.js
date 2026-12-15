/* ============================================================
   EISHERT BOT — reports.js
   Risk Management, Trade History, AI Reports, Settings
   ============================================================ */

const Reports = (() => {

  const fmt  = (n, d = 2) => n?.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }) ?? '—';
  const fmtU = n => '$' + fmt(n);
  const pnlClass = n => n >= 0 ? 'text-green' : 'text-red';
  const pnlSign  = n => n >= 0 ? '+' : '';

  /* ══════════════════════════════════════════════════════════
     RISK MANAGEMENT
  ══════════════════════════════════════════════════════════ */

  function initRisk() {
    const r = DEMO.riskSettings;

    // Populate editable fields
    const riskFields = {
      'risk-per-trade':       r.riskPerTrade,
      'risk-daily-loss':      r.dailyLossLimit,
      'risk-max-drawdown':    r.maxDrawdown,
      'risk-max-positions':   r.maxOpenPositions,
      'risk-max-daily':       r.maxDailyTrades,
      'risk-max-exposure':    r.maxTotalExposure,
      'risk-stop-loss':       r.defaultStopLoss,
      'risk-take-profit':     r.defaultTakeProfit,
      'risk-fee-allowance':   r.tradingFeeAllowance,
      'risk-slippage':        r.slippageAllowance,
    };

    Object.entries(riskFields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.value = val;
    });

    // Live display values on range inputs
    document.querySelectorAll('.risk-range').forEach(input => {
      const display = document.getElementById(input.id + '-val');
      if (display) display.textContent = input.value + '%';
      input.addEventListener('input', () => {
        if (display) display.textContent = input.value + '%';
      });
    });

    // Status cards
    const expEl  = document.getElementById('risk-current-exposure');
    const dLEl   = document.getElementById('risk-daily-used');
    if (expEl) expEl.textContent = r.currentExposure + '%';
    if (dLEl)  dLEl.textContent  = r.dailyLossUsed + '%';

    // Progress bars
    const expBar = document.getElementById('risk-exposure-bar');
    const dlBar  = document.getElementById('risk-daily-bar');
    if (expBar) expBar.style.width = (r.currentExposure / r.maxTotalExposure * 100) + '%';
    if (dlBar)  dlBar.style.width  = (r.dailyLossUsed / r.dailyLossLimit * 100) + '%';

    // Warnings
    renderRiskWarnings();

    // Save button — PATCH the real backend risk config
    const saveBtn = document.getElementById('risk-save-btn');
    if (saveBtn) {
      saveBtn.addEventListener('click', async () => {
        const getVal = id => parseFloat(document.getElementById(id)?.value);
        const payload = {
          risk_per_trade_pct:     getVal('risk-per-trade'),
          daily_loss_limit_pct:   getVal('risk-daily-loss'),
          max_drawdown_pct:       getVal('risk-max-drawdown'),
          max_open_positions:     parseInt(getVal('risk-max-positions')),
          max_daily_trades:       parseInt(getVal('risk-max-daily')),
          max_total_exposure_pct: getVal('risk-max-exposure'),
          default_stop_loss_pct:  getVal('risk-stop-loss'),
          default_take_profit_pct:getVal('risk-take-profit'),
          fee_allowance_pct:      getVal('risk-fee-allowance'),
          slippage_allowance_pct: getVal('risk-slippage'),
        };
        // Strip NaN values
        Object.keys(payload).forEach(k => {
          if (Number.isNaN(payload[k]) || payload[k] == null) delete payload[k];
        });

        const result = await RiskAPI.updateConfig(payload);
        if (result?.updated) {
          App.toast('success', 'Risk Settings Saved', 'Your risk parameters have been updated and enforced by the backend.');
        } else {
          App.toast('info', 'Demo Mode', 'Backend offline — settings not persisted.');
        }
      });
    }

    // Load live risk status from backend
    loadLiveRiskStatus();
  }

  async function loadLiveRiskStatus() {
    const cfg = await RiskAPI.getConfig();
    if (cfg) {
      const map = {
        'risk-per-trade':       cfg.risk_per_trade_pct,
        'risk-daily-loss':      cfg.daily_loss_limit_pct,
        'risk-max-drawdown':    cfg.max_drawdown_pct,
        'risk-max-positions':   cfg.max_open_positions,
        'risk-max-daily':       cfg.max_daily_trades,
        'risk-max-exposure':    cfg.max_total_exposure_pct,
        'risk-stop-loss':       cfg.default_stop_loss_pct,
        'risk-take-profit':     cfg.default_take_profit_pct,
        'risk-fee-allowance':   cfg.fee_allowance_pct,
        'risk-slippage':        cfg.slippage_allowance_pct,
      };
      Object.entries(map).forEach(([id, val]) => {
        const el = document.getElementById(id);
        if (el && val != null) el.value = val;
      });
      document.querySelectorAll('.risk-range').forEach(input => {
        const d = document.getElementById(input.id + '-val');
        if (d) d.textContent = input.value + '%';
      });
    }

    const daily = await RiskAPI.getDailyStatus();
    if (daily) {
      const dLEl = document.getElementById('risk-daily-used');
      const dlBar = document.getElementById('risk-daily-bar');
      const usedPct = daily.daily_loss_used_pct || 0;
      const limitPct = daily.daily_loss_limit_pct || 5;
      if (dLEl) dLEl.textContent = usedPct.toFixed(2) + '%';
      if (dlBar) dlBar.style.width = Math.min(100, usedPct / limitPct * 100) + '%';

      // Trades today indicator if present
      const tradesEl = document.getElementById('risk-trades-today');
      if (tradesEl) tradesEl.textContent = `${daily.trades_today} / ${daily.remaining_trades + daily.trades_today}`;
    }

    const status = await BotAPI.getRiskStatus();
    if (status) {
      const openCount = status.open_position_count || 0;
      const maxPos = status.risk_config?.max_open_positions || 3;
      const expEl = document.getElementById('risk-current-exposure');
      const expBar = document.getElementById('risk-exposure-bar');
      // Exposure estimate: open positions / max positions as proxy display
      const expPct = Math.min(100, (openCount / maxPos) * (status.risk_config?.max_total_exposure_pct || 40));
      if (expEl) expEl.textContent = expPct.toFixed(1) + '%';
      if (expBar) expBar.style.width = (expPct / (status.risk_config?.max_total_exposure_pct || 40) * 100) + '%';
    }
  }

  function renderRiskWarnings() {
    const container = document.getElementById('risk-warnings');
    if (!container) return;

    const r = DEMO.riskSettings;
    const warnings = [...r.warnings];

    if (r.currentExposure / r.maxTotalExposure > 0.8) {
      warnings.push({ level: 'high', message: `Exposure at ${r.currentExposure}% — approaching maximum of ${r.maxTotalExposure}%.` });
    }

    if (warnings.length === 0) {
      container.innerHTML = `<div class="risk-warning level-low">✅ All risk parameters are within safe limits.</div>`;
      return;
    }

    container.innerHTML = warnings.map(w => `
      <div class="risk-warning level-${w.level}">
        ${w.level === 'high' ? '🚨' : w.level === 'medium' ? '⚠️' : 'ℹ️'} ${w.message}
      </div>`).join('');
  }

  /* ══════════════════════════════════════════════════════════
     TRADE HISTORY
  ══════════════════════════════════════════════════════════ */

  let tradeFilter = 'all';
  let tradeSort   = { field: 'date', asc: false };

  function getFilteredTrades() {
    let trades = [...DEMO.trades];

    if (tradeFilter === 'ai')     trades = trades.filter(t => t.mode === 'AI');
    if (tradeFilter === 'manual') trades = trades.filter(t => t.mode === 'Manual');
    if (tradeFilter === 'win')    trades = trades.filter(t => t.pnl > 0);
    if (tradeFilter === 'loss')   trades = trades.filter(t => t.pnl < 0);
    if (tradeFilter === 'open')   trades = trades.filter(t => t.status === 'Open');
    if (tradeFilter === 'closed') trades = trades.filter(t => t.status === 'Closed');

    return trades;
  }

  function renderTradeHistory() {
    const tbody = document.getElementById('history-tbody');
    if (!tbody) return;

    const trades = getFilteredTrades();

    if (trades.length === 0) {
      tbody.innerHTML = `<tr><td colspan="10" style="text-align:center;padding:28px;color:var(--text-muted);">No trades match the selected filter.</td></tr>`;
      return;
    }

    tbody.innerHTML = trades.map(t => {
      const pnlText = t.pnl != null
        ? `<span class="${pnlClass(t.pnl)}" style="font-weight:700;">${pnlSign(t.pnl)}${fmtU(Math.abs(t.pnl))}</span>`
        : `<span class="badge badge-blue">Open</span>`;

      return `
        <tr style="cursor:pointer;" onclick="Reports.showTradeDetail('${t.id}')">
          <td class="cell-mono" style="font-size:.8rem;">${t.id}</td>
          <td>
            <div style="display:flex;align-items:center;gap:8px;">
              <div class="coin-icon coin-${t.coin.split('/')[0]}" style="width:24px;height:24px;font-size:.65rem;">${t.coin[0]}</div>
              <span class="cell-primary">${t.coin}</span>
            </div>
          </td>
          <td><span class="badge ${t.type === 'BUY' ? 'badge-green' : 'badge-red'}">${t.type}</span></td>
          <td><span class="badge badge-grey">${t.mode}</span></td>
          <td>${fmtU(t.entry)}</td>
          <td class="hide-mobile">${t.exit ? fmtU(t.exit) : '—'}</td>
          <td class="hide-mobile">${t.amount}</td>
          <td class="hide-mobile text-muted">${fmtU(t.fees)}</td>
          <td>${pnlText}</td>
          <td class="hide-mobile text-muted">${t.date}</td>
        </tr>`;
    }).join('');
  }

  function showTradeDetail(tradeId) {
    const t = DEMO.trades.find(x => x.id === tradeId);
    if (!t) return;

    const pnlText = t.pnl != null
      ? `<span class="${pnlClass(t.pnl)}" style="font-weight:800;font-size:1.1rem;">${pnlSign(t.pnl)}${fmtU(Math.abs(t.pnl))}</span>`
      : `<span class="badge badge-blue" style="font-size:.88rem;">Position Open</span>`;

    App.showModal({
      title: `📊 Trade ${t.id}`,
      body: `
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:16px;">
          <div class="coin-icon coin-${t.coin.split('/')[0]}" style="width:40px;height:40px;font-size:.9rem;">${t.coin[0]}</div>
          <div>
            <div style="font-size:1.1rem;font-weight:800;">${t.coin}</div>
            <div style="display:flex;gap:6px;margin-top:3px;">
              <span class="badge ${t.type === 'BUY' ? 'badge-green' : 'badge-red'}">${t.type}</span>
              <span class="badge badge-grey">${t.mode}</span>
              <span class="badge ${t.status === 'Open' ? 'badge-blue' : 'badge-grey'}">${t.status}</span>
            </div>
          </div>
        </div>
        <div class="info-row"><span class="info-row-label">Entry Price</span><span class="info-row-value">${fmtU(t.entry)}</span></div>
        <div class="info-row"><span class="info-row-label">Exit Price</span><span class="info-row-value">${t.exit ? fmtU(t.exit) : '—'}</span></div>
        <div class="info-row"><span class="info-row-label">Amount</span><span class="info-row-value">${t.amount} ${t.coin.split('/')[0]}</span></div>
        <div class="info-row"><span class="info-row-label">Trading Fees</span><span class="info-row-value text-muted">${fmtU(t.fees)}</span></div>
        <div class="info-row"><span class="info-row-label">Realised P&L</span><span class="info-row-value">${pnlText}</span></div>
        <div class="info-row"><span class="info-row-label">Date</span><span class="info-row-value">${t.date}</span></div>
        <div class="info-row"><span class="info-row-label">Trade ID</span><span class="info-row-value cell-mono" style="font-size:.8rem;">${t.id}</span></div>`,
      confirmText: 'Close',
      confirmClass: 'btn-outline',
    });
  }

  function initTradeHistory() {
    renderTradeHistory();

    // Load live trade history from backend
    loadLiveTradeHistory();

    document.querySelectorAll('.trade-filter-chip').forEach(chip => {
      chip.addEventListener('click', () => {
        document.querySelectorAll('.trade-filter-chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        tradeFilter = chip.dataset.filter;
        renderTradeHistory();
      });
    });
  }

  async function loadLiveTradeHistory() {
    const data = await TradingAPI.getHistory(50);
    if (!data || !data.trades || data.trades.length === 0) return;

    DEMO.trades = data.trades.map(t => ({
      id:       t.id.slice(-8).toUpperCase(),
      coin:     t.symbol,
      type:     t.side === 'long' || t.side === 'Buy' ? 'BUY' : 'SELL',
      mode:     t.source === 'ai_auto' ? 'AI' : 'Manual',
      entry:    t.entry_price,
      exit:     t.exit_price,
      amount:   t.quantity,
      fees:     t.total_fees,
      pnl:      t.status === 'closed' ? t.realised_pnl : null,
      date:     (t.closed_at || t.opened_at || '').slice(0, 10),
      status:   t.status === 'open' ? 'Open' : 'Closed',
    }));
    renderTradeHistory();
  }

  /* ══════════════════════════════════════════════════════════
     AI REPORTS
  ══════════════════════════════════════════════════════════ */

  function initReports() {
    const r = DEMO.dailyReport;

    // Summary stats
    const fields = {
      'rep-trades':  r.tradesExecuted,
      'rep-profit':  fmtU(r.profits),
      'rep-loss':    fmtU(Math.abs(r.losses)),
      'rep-fees':    fmtU(r.fees),
      'rep-net':     (r.netPerformance >= 0 ? '+' : '') + fmtU(r.netPerformance),
      'rep-winrate': r.winRate.toFixed(1) + '%',
      'rep-research': r.researchCompleted,
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) {
        el.textContent = val;
        if (id === 'rep-net') el.className = `report-metric-value ${pnlClass(r.netPerformance)}`;
      }
    });

    // Market conditions
    const mcEl = document.getElementById('rep-market-conditions');
    if (mcEl) mcEl.textContent = r.marketConditions;

    // Recommendations
    const recEl = document.getElementById('rep-recommendations');
    if (recEl) {
      recEl.innerHTML = r.recommendations.map(rec =>
        `<div style="padding:8px 10px;border-left:3px solid var(--gold);margin-bottom:6px;font-size:.86rem;color:var(--text-secondary);">💡 ${rec}</div>`
      ).join('');
    }

    // Mistakes
    const mistakeEl = document.getElementById('rep-mistakes');
    if (mistakeEl) {
      mistakeEl.innerHTML = r.mistakes.length
        ? r.mistakes.map(m => `<div style="padding:8px 10px;border-left:3px solid var(--red);margin-bottom:6px;font-size:.86rem;color:var(--text-secondary);">⚠️ ${m}</div>`).join('')
        : `<div style="color:var(--text-muted);font-size:.86rem;">No significant mistakes identified today.</div>`;
    }

    // Report period tabs — load real performance for each period
    document.querySelectorAll('.report-period-btn').forEach(btn => {
      btn.addEventListener('click', async () => {
        document.querySelectorAll('.report-period-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const periodMap = { Daily: 'daily', Weekly: 'weekly', Monthly: 'monthly', 'All-Time': 'all' };
        const period = periodMap[btn.textContent.trim()] || 'daily';
        const perf = await TradingAPI.getPerformance(period);
        if (perf) {
          const pf = {
            'rep-profit':  fmtU(perf.total_realised_profit),
            'rep-loss':    fmtU(Math.abs(perf.total_realised_loss)),
            'rep-fees':    fmtU(perf.total_fees),
            'rep-net':     (perf.net_pnl_after_fees >= 0 ? '+' : '') + fmtU(Math.abs(perf.net_pnl_after_fees)),
          };
          Object.entries(pf).forEach(([id, val]) => {
            const el = document.getElementById(id);
            if (el) el.textContent = val;
            if (id === 'rep-net') {
              const netEl = document.getElementById('rep-net');
              if (netEl) netEl.className = `report-metric-value ${pnlClass(perf.net_pnl_after_fees)}`;
            }
          });
          App.toast('success', `${btn.textContent.trim()} Report`, `Loaded real ${period} performance data.`);
        } else {
          App.toast('info', 'Report Period', `Showing ${btn.textContent.trim()} report (demo data — backend offline).`);
        }
      });
    });

    // Load today's real performance immediately
    loadLiveReport('daily');

    // Draw report equity chart
    setTimeout(drawReportChart, 100);
  }

  async function loadLiveReport(period) {
    const perf = await TradingAPI.getPerformance(period);
    if (!perf) return;

    const trades = (perf.record_count || 0);
    const profit = perf.total_realised_profit || 0;
    const loss   = Math.abs(perf.total_realised_loss || 0);
    const fees   = perf.total_fees || 0;
    const net    = perf.net_pnl_after_fees || 0;

    const fields = {
      'rep-profit': fmtU(profit),
      'rep-loss':   fmtU(loss),
      'rep-fees':   fmtU(fees),
      'rep-net':    (net >= 0 ? '+' : '') + fmtU(Math.abs(net)),
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });
    const netEl = document.getElementById('rep-net');
    if (netEl) netEl.className = `report-metric-value ${pnlClass(net)}`;

    const tradesEl = document.getElementById('rep-trades');
    if (tradesEl) tradesEl.textContent = trades;
  }

  function drawReportChart() {
    const canvas = document.getElementById('report-equity-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.offsetWidth || 600;
    const H = canvas.offsetHeight || 180;
    canvas.width = W; canvas.height = H;
    ctx.clearRect(0, 0, W, H);

    const data = DEMO.equityHistory;
    const min  = Math.min(...data) * 0.998;
    const max  = Math.max(...data) * 1.002;
    const padX = 10, padY = 10;
    const plotW = W - padX * 2;
    const plotH = H - padY * 2;
    const xStep = plotW / (data.length - 1);
    const yScale = plotH / (max - min);

    const getX = i => padX + i * xStep;
    const getY = v => padY + plotH - (v - min) * yScale;

    const grad = ctx.createLinearGradient(0, padY, 0, H);
    grad.addColorStop(0, 'rgba(38,224,127,0.2)');
    grad.addColorStop(1, 'rgba(38,224,127,0.0)');

    ctx.beginPath();
    ctx.moveTo(getX(0), getY(data[0]));
    data.forEach((v, i) => ctx.lineTo(getX(i), getY(v)));
    ctx.lineTo(getX(data.length - 1), H);
    ctx.lineTo(getX(0), H);
    ctx.closePath();
    ctx.fillStyle = grad; ctx.fill();

    ctx.beginPath();
    ctx.moveTo(getX(0), getY(data[0]));
    data.forEach((v, i) => ctx.lineTo(getX(i), getY(v)));
    ctx.strokeStyle = '#26E07F'; ctx.lineWidth = 2;
    ctx.lineJoin = 'round'; ctx.stroke();

    window.addEventListener('resize', drawReportChart);
  }

  /* ══════════════════════════════════════════════════════════
     SETTINGS
  ══════════════════════════════════════════════════════════ */

  function initSettings() {
    // Populate account info
    const a = DEMO.account;
    const fields = {
      'set-name':      a.name,
      'set-email':     a.email,
      'set-tier':      a.tier,
      'set-join-date': a.joinDate,
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.value !== undefined ? el.value = val : el.textContent = val;
    });

    // Settings nav
    document.querySelectorAll('.settings-nav-item').forEach(item => {
      item.addEventListener('click', () => {
        document.querySelectorAll('.settings-nav-item').forEach(i => i.classList.remove('active'));
        document.querySelectorAll('.settings-panel').forEach(p => p.classList.remove('active'));
        item.classList.add('active');
        const panel = document.getElementById('set-panel-' + item.dataset.panel);
        if (panel) panel.classList.add('active');
      });
    });

    // Theme buttons
    document.querySelectorAll('.theme-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.theme-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        App.toast('info', 'Theme', `${btn.dataset.theme} theme selected (full theming in Prompt 2).`);
      });
    });

    // Save buttons
    document.querySelectorAll('.settings-save-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        App.toast('success', 'Settings Saved', 'Your changes have been saved (simulated).');
      });
    });

    // Password save
    const pwBtn = document.getElementById('set-change-password');
    if (pwBtn) {
      pwBtn.addEventListener('click', () => {
        App.toast('success', 'Password Updated (Simulated)', 'Real password management requires backend auth (Prompt 2).');
      });
    }

    // 2FA toggle
    const tfaToggle = document.getElementById('set-2fa-toggle');
    if (tfaToggle) {
      tfaToggle.addEventListener('change', () => {
        App.toast('info', '2FA', tfaToggle.checked
          ? '2FA enabled (simulated). Real implementation requires backend.'
          : '2FA disabled (simulated).');
      });
    }
  }

  /* ── Init dispatcher ─────────────────────────────────────── */
  function init(page) {
    if (page === 'risk')          initRisk();
    if (page === 'trade-history') initTradeHistory();
    if (page === 'reports')       initReports();
    if (page === 'settings')      initSettings();
  }

  return { init, showTradeDetail };

})();
