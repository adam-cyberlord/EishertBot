/* ============================================================
   EISHERT BOT — payments.js
   Eishert Payments — wired to the backend payments API
   ============================================================ */

const Payments = (() => {

  const fmt  = (n, d = 2) => n?.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }) ?? '—';
  const fmtU = n => '$' + fmt(n);

  /* ══════════════════════════════════════════════════════════
     EISHERT PAYMENTS
  ══════════════════════════════════════════════════════════ */

  function renderWalletOverview() {
    const w = DEMO.wallet;
    const els = {
      'pay-total-balance': fmtU(w.totalBalance),
      'pay-usdt-balance':  fmt(w.usdtBalance) + ' USDT',
      'pay-available':     fmtU(w.availableBalance),
      'pay-address':       w.address,
      'pay-network':       w.network,
    };
    Object.entries(els).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });
  }

  function renderTransactionHistory() {
    const tbody = document.getElementById('pay-tx-tbody');
    if (!tbody) return;

    const typeIcon = { Receive: '📥', Send: '📤', 'P2P Sale': '🔄', 'P2P Buy': '🔄' };
    const statusClass = { Completed: 'badge-green', Pending: 'badge-gold', Failed: 'badge-red' };

    tbody.innerHTML = DEMO.transactions.map(tx => `
      <tr>
        <td class="cell-mono">${tx.id}</td>
        <td>${typeIcon[tx.type] || '💳'} ${tx.type}</td>
        <td class="${tx.amount >= 0 ? 'text-green' : 'text-red'}" style="font-weight:700;">
          ${tx.amount >= 0 ? '+' : ''}${fmt(tx.amount)} ${tx.currency}
        </td>
        <td class="hide-mobile">${tx.fee > 0 ? fmtU(tx.fee) : '—'}</td>
        <td><span class="badge ${statusClass[tx.status] || 'badge-grey'}">${tx.status}</span></td>
        <td class="hide-mobile text-muted">${tx.ref}</td>
        <td class="text-muted">${tx.date}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="Payments.showTxDetail('${tx.id}')">View</button>
        </td>
      </tr>`).join('');
  }

  function showTxDetail(txId) {
    const tx = DEMO.transactions.find(t => t.id === txId);
    if (!tx) return;

    const statusClass = { Completed: 'badge-green', Pending: 'badge-gold', Failed: 'badge-red' };
    App.showModal({
      title: `💳 Transaction ${tx.id}`,
      body: `
        <div class="info-row"><span class="info-row-label">Type</span><span class="info-row-value">${tx.type}</span></div>
        <div class="info-row"><span class="info-row-label">Amount</span>
          <span class="info-row-value ${tx.amount >= 0 ? 'text-green' : 'text-red'}" style="font-weight:800;font-size:1.1rem;">
            ${tx.amount >= 0 ? '+' : ''}${fmt(tx.amount)} ${tx.currency}
          </span>
        </div>
        <div class="info-row"><span class="info-row-label">Network Fee</span><span class="info-row-value">${tx.fee > 0 ? fmtU(tx.fee) : 'None'}</span></div>
        <div class="info-row"><span class="info-row-label">Reference</span><span class="info-row-value">${tx.ref}</span></div>
        <div class="info-row"><span class="info-row-label">Date</span><span class="info-row-value">${tx.date}</span></div>
        <div class="info-row"><span class="info-row-label">Status</span><span class="badge ${statusClass[tx.status] || 'badge-grey'}">${tx.status}</span></div>
        <div class="info-row"><span class="info-row-label">Transaction ID</span><span class="info-row-value cell-mono" style="font-size:.8rem;">${tx.id}-${Date.now().toString(36).toUpperCase()}</span></div>
        <div class="mt-16" style="font-size:.78rem;color:var(--text-muted);">Transaction recorded via the backend. On-chain confirmation depends on the wallet provider.</div>`,
      confirmText: 'Close',
      confirmClass: 'btn-outline',
    });
  }

  /* ── Payment Actions ─────────────────────────────────────── */
  function showReceiveModal() {
    App.showModal({
      title: '📥 Receive USDT',
      body: `
        <p style="color:var(--text-secondary);font-size:.88rem;margin-bottom:16px;">Share your wallet address or QR code to receive USDT.</p>
        <div class="qr-placeholder">▓▓▓</div>
        <div style="margin-top:16px;padding:12px 14px;background:var(--bg-input);border-radius:var(--radius-md);font-family:monospace;font-size:.82rem;word-break:break-all;text-align:center;">${DEMO.wallet.address}</div>
        <div class="info-row mt-16"><span class="info-row-label">Network</span><span class="info-row-value">${DEMO.wallet.network}</span></div>
        <div class="info-row"><span class="info-row-label">Currency</span><span class="info-row-value">USDT</span></div>
        <div class="mt-16" style="font-size:.78rem;color:var(--text-muted);">${walletNote || 'Verify the network before sending — wrong-network transfers are irreversible.'}</div>`,
      confirmText: 'Copy Address',
      confirmClass: 'btn-primary',
      onConfirm: () => {
        navigator.clipboard?.writeText(DEMO.wallet.address).catch(() => {});
        App.toast('success', 'Copied', 'Wallet address copied to clipboard.');
      },
    });
  }

  function showSendModal() {
    App.showModal({
      title: '📤 Send USDT',
      body: `
        <div class="form-group">
          <label class="form-label">Recipient Address</label>
          <input class="form-control" id="send-address" placeholder="Enter wallet address (TRC-20)" />
        </div>
        <div class="form-group">
          <label class="form-label">Amount (USDT)</label>
          <input class="form-control" id="send-amount" type="number" placeholder="0.00" />
        </div>
        <div class="form-group">
          <label class="form-label">Network</label>
          <select class="form-control" id="send-network">
            <option>TRC-20 (TRON)</option>
            <option>ERC-20 (Ethereum)</option>
            <option>BEP-20 (BNB Chain)</option>
          </select>
        </div>
        <div class="info-row">
          <span class="info-row-label">Available Balance</span>
          <span class="info-row-value text-gold">${fmt(DEMO.wallet.usdtBalance)} USDT</span>
        </div>
        <div class="info-row">
          <span class="info-row-label">Estimated Network Fee</span>
          <span class="info-row-value text-muted">~1.00 USDT</span>
        </div>
        <div class="mt-16" style="font-size:.78rem;color:var(--gold);">Transfers are recorded by the backend and completed via your Bybit account withdrawal. Explicit confirmation required.</div>`,
      confirmText: 'Send USDT',
      confirmClass: 'btn-primary',
      onConfirm: async () => {
        const addr    = document.getElementById('send-address')?.value?.trim();
        const amount  = parseFloat(document.getElementById('send-amount')?.value || 0);
        const networkSel = document.getElementById('send-network')?.value || 'TRC-20 (TRON)';
        const network = networkSel.startsWith('ERC') ? 'ERC-20'
                      : networkSel.startsWith('BEP') ? 'BEP-20' : 'TRC-20';

        if (!addr || amount <= 0) {
          App.toast('error', 'Invalid Input', 'Please fill in all fields.');
          return;
        }

        // Explicit confirmation step before backend submission
        App.showModal({
          title: '⚠️ Confirm Transfer',
          body: `<p>Send <strong>${amount} USDT</strong> to:</p>
                 <p class="cell-mono" style="font-size:.8rem;word-break:break-all;">${addr}</p>
                 <p style="color:var(--gold);font-size:.82rem;">Network: ${network}. Transfers are irreversible once confirmed.</p>`,
          confirmText: 'Confirm & Send',
          confirmClass: 'btn-danger',
          onConfirm: async () => {
            const result = await PaymentsAPI.initiatesSend({
              to_address: addr, amount, network, description: 'USDT transfer',
            });
            if (result && result.success) {
              App.toast('success', 'Transfer Recorded', result.note || 'Transaction recorded. Complete via Bybit withdrawal.');
              loadLivePayments();
            } else {
              App.toast('error', 'Send Failed', 'The transfer could not be recorded.');
            }
          },
        });
      },
    });
  }

  function showPaymentRequestModal() {
    App.showModal({
      title: '📋 Generate Payment Request',
      body: `
        <div class="form-group">
          <label class="form-label">Amount (USDT)</label>
          <input class="form-control" id="req-amount" type="number" placeholder="0.00" />
        </div>
        <div class="form-group">
          <label class="form-label">Reference / Note</label>
          <input class="form-control" id="req-note" placeholder="e.g. Invoice #001" />
        </div>
        <div class="mt-16" style="font-size:.78rem;color:var(--text-muted);">Requests generate a unique reference code you can share with your payer.</div>`,
      confirmText: 'Generate Request',
      confirmClass: 'btn-primary',
      onConfirm: async () => {
        const amount = parseFloat(document.getElementById('req-amount')?.value || 0);
        const note   = document.getElementById('req-note')?.value || '';
        if (!amount || amount <= 0) {
          App.toast('error', 'Invalid Amount', 'Enter a valid amount.');
          return;
        }
        const result = await PaymentsAPI.createRequest({
          amount, description: note, currency: 'USDT',
        });
        if (result && result.reference_code) {
          App.toast('success', 'Payment Request Created',
            `Reference: ${result.reference_code}. Share it with your payer.`);
        } else {
          App.toast('info', 'Demo Mode', 'Backend offline — request not persisted.');
        }
      },
    });
  }

  function initPaymentActions() {
    const actions = {
      'pay-btn-receive':  showReceiveModal,
      'pay-btn-send':     showSendModal,
      'pay-btn-request':  showPaymentRequestModal,
      'pay-btn-transfer': () => App.toast('info', 'Coming Soon', 'Internal transfer UI opens in a future update.'),
      'pay-btn-pay-person':   () => App.toast('info', 'Coming Soon', 'Pay individual feature coming soon.'),
      'pay-btn-pay-business': () => App.toast('info', 'Coming Soon', 'Pay business feature coming soon.'),
      'pay-btn-scan':         () => App.toast('info', 'QR Scanner', 'Camera QR scanning requires device access (Prompt 2).'),
      'pay-btn-history':      () => App.toast('info', 'History', 'Scroll down to view full transaction history.'),
    };
    Object.entries(actions).forEach(([id, fn]) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener('click', fn);
    });
  }

  function initPayments() {
    renderWalletOverview();
    renderTransactionHistory();
    initPaymentActions();
    loadLivePayments();
  }

  /* ── Live data from backend ───────────────────────────────── */
  async function loadLivePayments() {
    // Wallet / receive info
    const wallet = await PaymentsAPI.getWallet('TRC-20');
    if (wallet && wallet.address) {
      DEMO.wallet.address = wallet.address;
      DEMO.wallet.network = wallet.network || 'TRC-20';
      renderWalletOverview();
    }

    // Transaction history
    const txData = await PaymentsAPI.getTransactions(30);
    if (txData && txData.transactions && txData.transactions.length > 0) {
      DEMO.transactions = txData.transactions.map(t => ({
        id:       (t.tx_reference || t.id).toString(),
        type:     t.tx_type === 'send' ? 'Send' : t.tx_type === 'receive' ? 'Receive' : 'Transfer',
        amount:   t.tx_type === 'send' ? -Math.abs(t.amount) : Math.abs(t.amount),
        currency: t.currency || 'USDT',
        status:   t.status === 'confirmed' || t.status === 'completed' ? 'Completed'
                : t.status === 'failed' ? 'Failed' : 'Pending',
        date:     (t.created_at || '').slice(0, 10),
        ref:      t.description || t.tx_reference || '',
        fee:      t.network_fee || 0,
        _uuid:    t.id,
      }));
      renderTransactionHistory();
    }

    // Balance from exchange if connected
    const bal = await ExchangeAPI.getBalance();
    if (bal && bal.total_equity != null) {
      DEMO.wallet.totalBalance    = bal.total_equity;
      DEMO.wallet.availableBalance = bal.available_balance;
      DEMO.wallet.usdtBalance      = (bal.asset_balances || {}).USDT || bal.available_balance;
      renderWalletOverview();
    }
  }

  /* ── Init dispatcher ─────────────────────────────────────── */
  function init(page) {
    if (page === 'payments') initPayments();
    // P2P trading removed per Prompt 3/4 — users handle P2P on their exchange directly.
  }

  return { init, showTxDetail };

})();
