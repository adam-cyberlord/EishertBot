/* ============================================================
   EISHERT BOT — settings.js
   Handles: API Keys & Integrations panel, settings nav routing,
   account profile save, password change.

   All credential operations go through the backend API.
   Keys are NEVER stored in localStorage or sessionStorage.
   ============================================================ */

const SettingsModule = (() => {

  /* ── Settings nav ──────────────────────────────────────────── */
  function initSettingsNav() {
    document.querySelectorAll('.settings-nav-item').forEach(item => {
      item.addEventListener('click', () => {
        document.querySelectorAll('.settings-nav-item').forEach(i => i.classList.remove('active'));
        document.querySelectorAll('.settings-panel').forEach(p => p.classList.remove('active'));
        item.classList.add('active');
        const panel = document.getElementById(`set-panel-${item.dataset.panel}`);
        if (panel) panel.classList.add('active');

        // Lazy-load API keys panel when first opened
        if (item.dataset.panel === 'api-keys') loadApiKeysPanel();
        if (item.dataset.panel === 'exchange') loadExchangeStatusPanel();
      });
    });
  }

  /* ── Show/hide password toggles ───────────────────────────── */
  function initShowHideToggles() {
    document.querySelectorAll('[data-toggle-target]').forEach(btn => {
      btn.addEventListener('click', () => {
        const input = document.getElementById(btn.dataset.toggleTarget);
        if (!input) return;
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        btn.textContent = show ? '🙈' : '👁';
      });
    });
  }

  /* ── Feedback helper ───────────────────────────────────────── */
  function showFeedback(elId, message, type = 'info') {
    const el = document.getElementById(elId);
    if (!el) return;
    el.className = `settings-feedback ${type}`;
    el.textContent = message;
    el.style.display = 'block';
    setTimeout(() => { el.style.display = 'none'; }, 6000);
  }

  /* ── Health card helper ────────────────────────────────────── */
  function setHealthCard(id, status, label) {
    const card = document.getElementById(id);
    if (!card) return;
    const dot = card.querySelector('.hc-dot');
    const lbl = card.querySelector('.hc-label');
    if (dot) {
      dot.className = 'hc-dot';
      if (status === 'connected') dot.classList.add('ok');
      else if (status === 'error') dot.classList.add('error');
      else if (status === 'checking') dot.classList.add('checking');
      else dot.classList.add('na');
    }
    if (lbl && label) lbl.textContent = label;
  }

  /* ── Status dot helper ─────────────────────────────────────── */
  function setStatusRow(dotId, labelId, detailId, status, label, detail) {
    const dot = document.getElementById(dotId);
    const lbl = document.getElementById(labelId);
    const det = document.getElementById(detailId);
    if (dot) {
      dot.className = 'api-status-dot ' + (status || 'not_tested');
    }
    if (lbl && label) lbl.textContent = label;
    if (det && detail) det.textContent = detail;
  }

  const STATUS_LABELS = {
    connected:          'Connected',
    failed:             'Connection Failed',
    invalid_key:        'Invalid Key',
    not_tested:         'Not Tested',
    not_configured:     'Not Configured',
    service_unavailable:'Service Unavailable',
    free_tier:          'Free Tier (No Key)',
  };

  /* ── Load API Keys panel ──────────────────────────────────── */
  async function loadApiKeysPanel() {
    // Set all cards to checking state
    ['hc-database','hc-redis','hc-openai','hc-bybit'].forEach(id => {
      setHealthCard(id, 'checking', id.replace('hc-','').charAt(0).toUpperCase() + id.slice(4));
    });
    setStatusRow('openai-status-dot','openai-status-label','openai-status-detail','not_tested','Loading…','');
    setStatusRow('bybit-status-dot','bybit-status-label','bybit-status-detail','not_tested','Loading…','');
    setStatusRow('tv-status-dot','tv-status-label','tv-status-detail','not_tested','Loading…','');

    const data = await apiGet('/settings/integrations');
    if (data) _renderIntegrationsStatus(data);
  }

  function _renderIntegrationsStatus(data) {
    // OpenAI
    const oa = data.openai || {};
    const oaStatus = oa.connection_status || (oa.configured ? 'not_tested' : 'not_configured');
    const oaLabel  = STATUS_LABELS[oaStatus] || oaStatus;
    const oaDetail = oa.configured
      ? `Key ending …${oa.key_hint || '????'} · Model: ${oa.model || 'gpt-4o'}`
      : (oa.env_key_configured ? 'Using system environment key.' : 'No key configured.');
    setStatusRow('openai-status-dot','openai-status-label','openai-status-detail', oaStatus, oaLabel, oaDetail);

    const modelSel = document.getElementById('openai-model-select');
    if (modelSel && oa.model) modelSel.value = oa.model;

    // Bybit
    const by = data.bybit || {};
    const byStatus = by.connection_status || (by.configured ? 'not_tested' : 'not_configured');
    const byLabel  = STATUS_LABELS[byStatus] || byStatus;
    const byDetail = by.configured
      ? `Key ending …${by.key_hint || '????'} · ${(by.extra_config || {}).environment || 'testnet'}`
      : 'No credentials configured.';
    setStatusRow('bybit-status-dot','bybit-status-label','bybit-status-detail', byStatus, byLabel, byDetail);

    const envSel = document.getElementById('bybit-env-select');
    if (envSel) envSel.value = (by.extra_config || {}).is_testnet === false ? 'mainnet' : 'testnet';

    // TradingView (keyless market-analysis provider)
    const tv = data.tradingview || {};
    const tvStatus = tv.connection_status || (tv.configured ? 'not_tested' : 'not_tested');
    setStatusRow('tv-status-dot','tv-status-label','tv-status-detail', tvStatus,
      tv.embed_enabled === false ? 'Configured — Embeds Disabled' : (STATUS_LABELS[tvStatus] || tvStatus),
      tv.embed_enabled === false
        ? 'Interactive charts hidden. Internal chart engine remains active.'
        : 'Official embed widgets enabled — no API key required for this integration.');
    const tvSel = document.getElementById('tv-embed-select');
    if (tvSel) tvSel.value = tv.embed_enabled === false ? 'disabled' : 'enabled';
    const tvUpdated = document.getElementById('tv-last-update');
    if (tvUpdated) tvUpdated.textContent =
      `Last successful data update: ${tv.last_tested ? new Date(tv.last_tested).toLocaleString() : '— (run Test Availability)'}`;

    // All integrations grouped by category
    const catWrap = document.getElementById('integrations-categories');
    if (catWrap && data.categories) {
      catWrap.innerHTML = data.categories.map(cat => `
        <div>
          <div style="font-size:.8rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gold);margin-bottom:8px;">${cat.label}</div>
          <div style="display:flex;flex-direction:column;gap:8px;">
            ${cat.providers.map(p => {
              const ok = ['connected','free_tier'].includes(p.connection_status);
              const isTv = p.provider === 'tradingview';
              const detail = isTv
                ? 'Official embed widgets — keyless. Chart embedding, not API data access.'
                : (p.detail || p.auth_model || '');
              return `
              <div style="display:flex;align-items:center;gap:10px;padding:10px 14px;background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius-md);">
                <div class="api-status-dot ${ok ? 'connected' : p.connection_status === 'invalid_key' || p.connection_status === 'failed' ? 'failed' : 'not_configured'}"></div>
                <div style="flex:1;">
                  <div style="font-size:.88rem;font-weight:600;">${p.label}${p.key_required ? '' : ' <span class="badge badge-grey" style="font-size:.64rem;">no key required</span>'}</div>
                  <div style="font-size:.76rem;color:var(--text-muted);">${detail}</div>
                </div>
                ${p.docs ? `<a href="${p.docs}" target="_blank" rel="noopener" class="btn btn-outline btn-sm">Docs</a>` : ''}
              </div>`;}).join('')}
          </div>
        </div>`).join('');
    }
  }

  /* ── Health check ─────────────────────────────────────────── */
  async function runHealthCheck() {
    ['hc-database','hc-redis','hc-openai','hc-bybit'].forEach(id => {
      setHealthCard(id, 'checking');
    });

    const data = await apiGet('/settings/health');
    if (!data) {
      ['hc-database','hc-redis','hc-openai','hc-bybit'].forEach(id => {
        setHealthCard(id, 'error', id.replace('hc-',''));
      });
      return;
    }

    const checks = data.checks || {};
    const map = { database: 'hc-database', redis: 'hc-redis', openai: 'hc-openai', bybit: 'hc-bybit' };
    Object.entries(map).forEach(([key, id]) => {
      const c = checks[key] || {};
      setHealthCard(id, c.status === 'connected' ? 'ok' : 'error');
    });

    App.toast(
      data.overall === 'ok' ? 'success' : 'warning',
      'System Health',
      data.overall === 'ok'
        ? 'All systems operational.'
        : 'One or more services need attention.',
    );
  }

  /* ── OpenAI save ──────────────────────────────────────────── */
  async function saveOpenAIKey() {
    const key   = document.getElementById('openai-key-input')?.value?.trim();
    const model = document.getElementById('openai-model-select')?.value || 'gpt-4o';

    if (!key) {
      showFeedback('openai-feedback', 'Please enter your OpenAI API key.', 'error');
      return;
    }
    if (!key.startsWith('sk-')) {
      showFeedback('openai-feedback', "OpenAI keys must start with 'sk-'.", 'error');
      return;
    }

    const btn = document.getElementById('btn-save-openai');
    if (btn) { btn.textContent = 'Saving…'; btn.disabled = true; }

    const result = await apiPost('/settings/openai', { api_key: key, model });

    if (btn) { btn.textContent = '💾 Save OpenAI Key'; btn.disabled = false; }

    if (result?.saved) {
      document.getElementById('openai-key-input').value = '';
      showFeedback('openai-feedback', result.message || 'Key saved and encrypted.', 'success');
      setStatusRow('openai-status-dot','openai-status-label','openai-status-detail',
        'not_tested', 'Saved — Not Tested', `Model: ${model}. Click Test to verify.`);
    } else {
      showFeedback('openai-feedback', result?.detail || 'Failed to save key.', 'error');
    }
  }

  /* ── OpenAI test ──────────────────────────────────────────── */
  async function testOpenAIKey() {
    const btn = document.getElementById('btn-test-openai');
    if (btn) { btn.textContent = 'Testing…'; btn.disabled = true; }
    setStatusRow('openai-status-dot','openai-status-label','openai-status-detail',
      'checking', 'Testing…', 'Contacting OpenAI API…');

    const result = await apiPost('/settings/openai/test', {});

    if (btn) { btn.textContent = '🔌 Test Connection'; btn.disabled = false; }

    const status = result?.status || 'error';
    const msg    = result?.message || 'Unknown result';
    setStatusRow('openai-status-dot','openai-status-label','openai-status-detail',
      status, STATUS_LABELS[status] || status, msg);
    showFeedback('openai-feedback', msg, result?.connected ? 'success' : 'error');

    if (result?.connected) setHealthCard('hc-openai', 'ok');
    else setHealthCard('hc-openai', 'error');
  }

  /* ── OpenAI delete ────────────────────────────────────────── */
  async function deleteOpenAIKey() {
    App.showModal({
      title: '🗑 Remove OpenAI Key',
      body: '<p>Remove the saved OpenAI API key? The AI features will stop working until a new key is added.</p>',
      confirmText: 'Remove Key',
      confirmClass: 'btn-danger',
      onConfirm: async () => {
        const result = await apiFetch('/settings/openai', { method: 'DELETE' });
        if (result?.deleted) {
          showFeedback('openai-feedback', 'OpenAI key removed.', 'info');
          setStatusRow('openai-status-dot','openai-status-label','openai-status-detail',
            'not_configured','Not Configured','No OpenAI key saved.');
          setHealthCard('hc-openai', 'na');
        }
      },
    });
  }

  /* ── Bybit save ───────────────────────────────────────────── */
  async function saveBybitCredentials() {
    const key    = document.getElementById('bybit-key-input')?.value?.trim();
    const secret = document.getElementById('bybit-secret-input')?.value?.trim();
    const isTest = document.getElementById('bybit-env-select')?.value !== 'mainnet';

    if (!key || !secret) {
      showFeedback('bybit-feedback', 'Please enter both API Key and Secret.', 'error');
      return;
    }

    if (!isTest) {
      const confirmed = await new Promise(resolve => {
        App.showModal({
          title: '⚠️ Mainnet Confirmation',
          body: `<p>You selected <strong>Mainnet</strong>. This will use <strong>real money</strong>.</p>
                 <p class="mt-8" style="color:var(--gold);">Ensure your key has <strong>Read + Spot Trading only</strong> — no Withdrawals.</p>`,
          confirmText: 'Yes, use Mainnet',
          confirmClass: 'btn-danger',
          onConfirm: () => resolve(true),
          onCancel:  () => resolve(false),
        });
      });
      if (!confirmed) return;
    }

    const btn = document.getElementById('btn-save-bybit');
    if (btn) { btn.textContent = 'Saving…'; btn.disabled = true; }

    const result = await apiPost('/settings/bybit', {
      api_key: key, api_secret: secret, is_testnet: isTest,
    });

    if (btn) { btn.textContent = '💾 Save Bybit Credentials'; btn.disabled = false; }

    if (result?.saved) {
      document.getElementById('bybit-key-input').value   = '';
      document.getElementById('bybit-secret-input').value = '';
      showFeedback('bybit-feedback', result.message || 'Credentials saved and encrypted.', 'success');
      setStatusRow('bybit-status-dot','bybit-status-label','bybit-status-detail',
        'not_tested','Saved — Not Tested', `${isTest ? 'Testnet' : 'Mainnet'}. Click Test to verify.`);
    } else {
      showFeedback('bybit-feedback', result?.detail || 'Failed to save credentials.', 'error');
    }
  }

  /* ── Bybit test ───────────────────────────────────────────── */
  async function testBybitCredentials() {
    const btn = document.getElementById('btn-test-bybit');
    if (btn) { btn.textContent = 'Testing…'; btn.disabled = true; }
    setStatusRow('bybit-status-dot','bybit-status-label','bybit-status-detail',
      'checking','Testing…','Contacting Bybit API…');

    const result = await apiPost('/settings/bybit/test', {});

    if (btn) { btn.textContent = '🔌 Test Connection'; btn.disabled = false; }

    if (!result) {
      showFeedback('bybit-feedback', 'No response from server.', 'error');
      return;
    }

    const status = result.status || 'error';
    const msg    = result.message || 'Unknown result';
    setStatusRow('bybit-status-dot','bybit-status-label','bybit-status-detail',
      status, STATUS_LABELS[status] || status, msg);
    showFeedback('bybit-feedback', msg, result.connected ? 'success' : 'error');

    if (result.connected) {
      setHealthCard('hc-bybit', 'ok');
      App.toast('success', 'Bybit Connected', msg);
    } else {
      setHealthCard('hc-bybit', 'error');
    }
  }

  /* ── Bybit delete ─────────────────────────────────────────── */
  async function deleteBybitCredentials() {
    App.showModal({
      title: '🗑 Disconnect Bybit',
      body:  '<p>Remove Bybit credentials and disconnect the exchange? Automated trading will stop.</p>',
      confirmText: 'Disconnect',
      confirmClass: 'btn-danger',
      onConfirm: async () => {
        const result = await apiFetch('/settings/bybit', { method: 'DELETE' });
        if (result?.deleted) {
          showFeedback('bybit-feedback', 'Bybit credentials removed.', 'info');
          setStatusRow('bybit-status-dot','bybit-status-label','bybit-status-detail',
            'not_configured','Not Configured','No Bybit credentials saved.');
          setHealthCard('hc-bybit', 'na');
        }
      },
    });
  }

  /* ── Exchange status panel ────────────────────────────────── */
  async function loadExchangeStatusPanel() {
    const dot    = document.getElementById('set-exchange-dot');
    const label  = document.getElementById('set-exchange-label');
    const detail = document.getElementById('set-exchange-detail');

    const data = await ExchangeAPI.getStatus();
    if (!data) {
      if (dot) dot.className = 'api-status-dot not_configured';
      if (label) label.textContent = 'Not Connected';
      if (detail) detail.textContent = 'Configure Bybit in the API Keys tab.';
      return;
    }

    const st = data.connection_status || (data.connected ? 'connected' : 'disconnected');
    if (dot) dot.className = `api-status-dot ${st}`;
    if (label) label.textContent = data.connected ? `Connected — ${data.is_testnet ? 'Testnet' : 'Mainnet'}` : 'Not Connected';
    if (detail) detail.textContent = data.connected
      ? `Equity: $${(data.total_equity||0).toLocaleString('en', {minimumFractionDigits:2})} · Last sync: ${data.last_synced ? new Date(data.last_synced).toLocaleTimeString() : 'N/A'}`
      : (data.note || 'Configure Bybit in the API Keys tab.');

    // Disconnect button
    const disconnBtn = document.getElementById('set-disconnect-exchange');
    if (disconnBtn) {
      disconnBtn.onclick = async () => {
        App.showModal({
          title: 'Disconnect Exchange',
          body:  '<p>Disconnect Bybit? Trading will stop.</p>',
          confirmText: 'Disconnect',
          confirmClass: 'btn-danger',
          onConfirm: async () => {
            await apiPost('/exchange/disconnect', {});
            App.toast('info', 'Disconnected', 'Bybit account disconnected.');
            loadExchangeStatusPanel();
          },
        });
      };
    }
  }

  /* ── Account settings save ────────────────────────────────── */
  function initAccountSettings() {
    // Populate from DEMO data
    const nameEl = document.getElementById('set-name');
    const emailEl = document.getElementById('set-email');
    const tierEl  = document.getElementById('set-tier');
    const joinEl  = document.getElementById('set-join-date');
    if (nameEl)  nameEl.value  = DEMO.account.name  || '';
    if (emailEl) emailEl.value = DEMO.account.email || '';
    if (tierEl)  tierEl.value  = DEMO.account.tier  || 'Standard';
    if (joinEl)  joinEl.value  = DEMO.account.joinDate || '';

    // Password change
    const changePwBtn = document.getElementById('set-change-password');
    if (changePwBtn) {
      changePwBtn.addEventListener('click', () => {
        App.toast('info', 'Password Change', 'Password change functionality requires backend authentication.');
      });
    }
  }

  /* ── TradingView configuration handlers ─────────────────── */
  async function saveTradingViewConfig() {
    const embed = document.getElementById('tv-embed-select')?.value !== 'disabled';
    const btn = document.getElementById('btn-save-tv');
    if (btn) { btn.textContent = 'Saving…'; btn.disabled = true; }
    const result = await TradingViewAPI.saveConfig(embed);
    if (btn) { btn.textContent = '💾 Save Configuration'; btn.disabled = false; }
    if (result?.saved) {
      showFeedback('tv-feedback', result.message || 'TradingView configuration saved.', 'success');
      setStatusRow('tv-status-dot','tv-status-label','tv-status-detail',
        embed ? 'connected' : 'not_tested',
        embed ? 'Configured — Embeds Enabled' : 'Configured — Embeds Disabled',
        embed ? 'Official embed widgets enabled — no API key required.'
              : 'Interactive charts hidden. Internal chart engine remains active.');
    } else {
      showFeedback('tv-feedback', result?.detail || 'Failed to save configuration.', 'error');
    }
  }

  async function testTradingViewAvailability() {
    const btn = document.getElementById('btn-test-tv');
    if (btn) { btn.textContent = 'Testing…'; btn.disabled = true; }
    setStatusRow('tv-status-dot','tv-status-label','tv-status-detail',
      'checking','Testing…','Contacting TradingView widget delivery…');
    const result = await TradingViewAPI.testAvailability();
    if (btn) { btn.textContent = '🔌 Test Availability'; btn.disabled = false; }
    const status = result?.status || 'service_unavailable';
    const msg = result?.message || 'No response from server.';
    setStatusRow('tv-status-dot','tv-status-label','tv-status-detail',
      status, STATUS_LABELS[status] || status, msg);
    showFeedback('tv-feedback', msg, result?.connected ? 'success' : 'error');
    const upd = document.getElementById('tv-last-update');
    if (upd && result?.connected) upd.textContent =
      `Last successful data update: ${new Date().toLocaleString()} (widget delivery verified)`;
  }

  async function resetTradingViewConfig() {
    App.showModal({
      title: 'Reset TradingView Configuration',
      body: '<p>Reset TradingView to defaults? Embeds will be re-enabled and the last availability result cleared.</p>',
      confirmText: 'Reset',
      confirmClass: 'btn-danger',
      onConfirm: async () => {
        const result = await TradingViewAPI.resetConfig();
        if (result?.deleted) {
          showFeedback('tv-feedback', 'TradingView configuration reset.', 'info');
          setStatusRow('tv-status-dot','tv-status-label','tv-status-detail',
            'not_tested','Not Tested','Official embed widgets enabled (default) — keyless.');
          const upd = document.getElementById('tv-last-update');
          if (upd) upd.textContent = 'Last successful data update: —';
        }
      },
    });
  }

  /* ── Init ─────────────────────────────────────────────────── */
  function init() {
    initSettingsNav();
    initShowHideToggles();
    initAccountSettings();

    // API Keys panel button bindings
    document.getElementById('btn-check-health')?.addEventListener('click', runHealthCheck);
    document.getElementById('btn-save-openai')?.addEventListener('click', saveOpenAIKey);
    document.getElementById('btn-test-openai')?.addEventListener('click', testOpenAIKey);
    document.getElementById('btn-delete-openai')?.addEventListener('click', deleteOpenAIKey);
    document.getElementById('btn-save-bybit')?.addEventListener('click', saveBybitCredentials);
    document.getElementById('btn-test-bybit')?.addEventListener('click', testBybitCredentials);
    document.getElementById('btn-delete-bybit')?.addEventListener('click', deleteBybitCredentials);
    document.getElementById('btn-save-tv')?.addEventListener('click', saveTradingViewConfig);
    document.getElementById('btn-test-tv')?.addEventListener('click', testTradingViewAvailability);
    document.getElementById('btn-delete-tv')?.addEventListener('click', resetTradingViewConfig);
  }

  return { init, loadApiKeysPanel, runHealthCheck };
})();
