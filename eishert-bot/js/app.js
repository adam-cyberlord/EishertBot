/* ============================================================
   EISHERT BOT — app.js
   Master controller: splash, auth, shell init, modal, toast,
   page routing dispatcher, global utilities
   ============================================================ */

const App = (() => {

  /* ── State ───────────────────────────────────────────────── */
  let modalCallback = null;
  let toastQueue    = [];

  /* ══════════════════════════════════════════════════════════
     SPLASH SCREEN
  ══════════════════════════════════════════════════════════ */

  function runSplash() {
    const splash = document.getElementById('splash-screen');
    const auth   = document.getElementById('auth-screen');

    // After loader animation completes, go to auth
    setTimeout(() => {
      if (splash) {
        splash.style.opacity = '0';
        splash.style.transition = 'opacity .4s ease';
        setTimeout(() => {
          splash.style.display = 'none';
          if (auth) auth.classList.add('active');
          initAuth();
        }, 400);
      }
    }, 3200);
  }

  /* ══════════════════════════════════════════════════════════
     AUTH
  ══════════════════════════════════════════════════════════ */

  function initAuth() {
    // Show/hide password toggles
    document.querySelectorAll('.toggle-password').forEach(btn => {
      btn.addEventListener('click', () => {
        const input = document.getElementById(btn.dataset.target);
        if (!input) return;
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        btn.textContent = show ? '🙈' : '👁';
      });
    });

    // Login form
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
      loginForm.addEventListener('submit', e => {
        e.preventDefault();
        const email = document.getElementById('login-email')?.value?.trim();
        const pass  = document.getElementById('login-password')?.value;

        if (!email || !pass) {
          showAuthError('login-error', 'Please enter your email and password.');
          return;
        }

        // Try real backend login; fall back to demo on failure
        const btn = loginForm.querySelector('button[type="submit"]');
        if (btn) { btn.textContent = 'Signing in…'; btn.disabled = true; }

        const proceed = async () => {
          const backendOk = await checkBackendHealth();
          if (backendOk) {
            const result = await AuthAPI.login(email, pass);
            if (result.success) {
              // Store user name from backend
              if (result.user?.name) DEMO.account.name = result.user.name;
              enterApp();
            } else {
              showAuthError('login-error', result.error || 'Invalid email or password.');
              if (btn) { btn.textContent = 'Sign In'; btn.disabled = false; }
            }
          } else {
            // Backend offline — allow demo access
            App.toast('info', 'Demo Mode', 'Backend offline. Running with simulated data.');
            enterApp();
          }
        };
        proceed();
      });
    }

    // Register form
    const regForm = document.getElementById('register-form');
    if (regForm) {
      regForm.addEventListener('submit', e => {
        e.preventDefault();
        const pass    = document.getElementById('reg-password')?.value;
        const confirm = document.getElementById('reg-confirm')?.value;

        if (pass !== confirm) {
          showAuthError('reg-error', 'Passwords do not match.');
          return;
        }

        const btn = regForm.querySelector('button[type="submit"]');
        if (btn) { btn.textContent = 'Creating account…'; btn.disabled = true; }

        const fname = document.getElementById('reg-fname')?.value?.trim() || '';
        const lname = document.getElementById('reg-lname')?.value?.trim() || '';
        const name  = [fname, lname].filter(Boolean).join(' ') || 'User';
        const email = document.getElementById('reg-email')?.value?.trim() || '';

        if (!email) {
          showAuthError('reg-error', 'Please enter your email address.');
          if (btn) { btn.textContent = 'Create Account'; btn.disabled = false; }
          return;
        }

        const proceed = async () => {
          const backendOk = await checkBackendHealth();
          if (backendOk) {
            const result = await AuthAPI.register(email, name, pass);
            if (result.success) {
              App.toast('success', 'Account Created', 'Your account is ready. Please sign in.');
              switchAuthView('login');
              // Pre-fill login email for convenience
              const loginEmail = document.getElementById('login-email');
              if (loginEmail) loginEmail.value = email;
            } else {
              showAuthError('reg-error', result.error || 'Registration failed. Please try again.');
            }
          } else {
            App.toast('info', 'Demo Mode', 'Backend offline — account not persisted.');
            switchAuthView('login');
          }
          if (btn) { btn.textContent = 'Create Account'; btn.disabled = false; }
        };
        proceed();
      });
    }

    // Switch between login and register
    document.querySelectorAll('.switch-to-login').forEach(el => {
      el.addEventListener('click', e => { e.preventDefault(); switchAuthView('login'); });
    });
    document.querySelectorAll('.switch-to-register').forEach(el => {
      el.addEventListener('click', e => { e.preventDefault(); switchAuthView('register'); });
    });

    // Forgot password
    document.querySelectorAll('.forgot-password-link').forEach(el => {
      el.addEventListener('click', e => {
        e.preventDefault();
        toast('info', 'Password Reset', 'Password reset requires backend authentication (Prompt 2).');
      });
    });
  }

  function showAuthError(containerId, message) {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.textContent = message;
    el.style.display = 'block';
    setTimeout(() => { el.style.display = 'none'; }, 4000);
  }

  function switchAuthView(view) {
    const loginView = document.getElementById('login-view');
    const regView   = document.getElementById('register-view');
    if (view === 'login') {
      loginView?.classList.add('active');
      regView?.classList.remove('active');
    } else {
      loginView?.classList.remove('active');
      regView?.classList.add('active');
    }
  }

  function enterApp() {
    const authScreen = document.getElementById('auth-screen');
    const appShell   = document.getElementById('app-shell');

    if (authScreen) {
      authScreen.style.opacity = '0';
      authScreen.style.transition = 'opacity .3s ease';
      setTimeout(() => { authScreen.classList.remove('active'); }, 300);
    }

    if (appShell) {
      appShell.classList.add('active');
      initAppShell();
    }
  }

  /* ══════════════════════════════════════════════════════════
     APP SHELL
  ══════════════════════════════════════════════════════════ */

  function initAppShell() {
    // Set user info in sidebar
    const nameEl = document.getElementById('sidebar-user-name');
    const roleEl = document.getElementById('sidebar-user-role');
    const avatEl = document.getElementById('sidebar-user-avatar');
    if (nameEl) nameEl.textContent = DEMO.account.name;
    if (roleEl) roleEl.textContent = DEMO.account.tier;
    if (avatEl) avatEl.textContent = DEMO.account.name[0].toUpperCase();

    // Init navigation
    Navigation.init();

    // Try to get real bot status from backend; fall back to demo state
    (async () => {
      const status = await BotAPI.getStatus();
      if (status) {
        DEMO.bot.status = status.bot_status;
        updateTopbarBotPill(status.bot_status);
        // Show live/paper/demo badge
        if (status.mode) {
          const modeMap = { live: '🔴 LIVE', paper: '📄 Paper', demo: '🟡 Demo' };
          App.toast(
            status.mode === 'live' ? 'warning' : 'info',
            'Trading Mode',
            `Connected in ${modeMap[status.mode] || status.mode} mode.`,
          );
        }
      } else {
        updateTopbarBotPill(DEMO.bot.status);
        showApiModeBanner();
      }
    })();

    // Page change listener
    window.addEventListener('pageChanged', e => {
      const page = e.detail.page;
      dispatchPageInit(page);
    });

    // Global logout
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
      logoutBtn.addEventListener('click', () => {
        showModal({
          title: '🚪 Sign Out',
          body: '<p>Are you sure you want to sign out of EISHERT BOT?</p>',
          confirmText: 'Sign Out',
          confirmClass: 'btn-danger',
          onConfirm: () => {
            AuthAPI.logout().finally(() => {
              const appShell = document.getElementById('app-shell');
              const authScreen = document.getElementById('auth-screen');
              if (appShell) appShell.classList.remove('active');
              if (authScreen) authScreen.classList.add('active');
              // Reset login form
              const btn = document.querySelector('#login-form button[type="submit"]');
              if (btn) { btn.textContent = 'Sign In'; btn.disabled = false; }
            });
          },
        });
      });
    }

    // Init dashboard on first load
    Dashboard.init();
  }

  /* ── Page init dispatcher ────────────────────────────────── */
  function dispatchPageInit(page) {
    const tradingPages  = ['ai-trading', 'manual-trading', 'strategy-lab'];
    const marketPages   = ['market-scanner', 'candlestick'];
    const financePages  = ['risk', 'trade-history', 'reports', 'settings'];

    if (page === 'dashboard')               Dashboard.init();
    else if (tradingPages.includes(page))   Trading.init(page);
    else if (marketPages.includes(page))    Market.init(page);
    else if (page === 'knowledge')          Knowledge.init();
    else if (page === 'payments')           Payments.init(page);
    else if (page === 'settings')           { Reports.init(page); SettingsModule.init(); }
    else if (financePages.includes(page))   Reports.init(page);
    // Note: P2P trading is not available inside EISHERT BOT (Prompt 3).
    // Users manage P2P directly on their exchange.
  }

  /* ══════════════════════════════════════════════════════════
     TOPBAR BOT PILL
  ══════════════════════════════════════════════════════════ */

  function updateTopbarBotPill(status) {
    const pill = document.getElementById('topbar-bot-pill');
    if (!pill) return;
    if (status === 'running') {
      pill.className = 'bot-status-pill running';
      pill.innerHTML = `<span class="status-dot pulse"></span> Bot Running`;
    } else {
      pill.className = 'bot-status-pill stopped';
      pill.innerHTML = `<span class="status-dot"></span> Bot Stopped`;
    }
  }

  /* ══════════════════════════════════════════════════════════
     MODAL
  ══════════════════════════════════════════════════════════ */

  function showModal({ title, body, confirmText = 'Confirm', confirmClass = 'btn-primary', cancelText = 'Cancel', onConfirm, onCancel } = {}) {
    const overlay = document.getElementById('modal-overlay');
    const titleEl = document.getElementById('modal-title');
    const bodyEl  = document.getElementById('modal-body');
    const confBtn = document.getElementById('modal-confirm');
    const cancBtn = document.getElementById('modal-cancel');

    if (!overlay) return;

    if (titleEl) titleEl.textContent = title || '';
    if (bodyEl)  bodyEl.innerHTML    = body || '';
    if (confBtn) {
      confBtn.textContent = confirmText;
      confBtn.className   = `btn ${confirmClass}`;
    }
    if (cancBtn) cancBtn.textContent = cancelText;

    modalCallback = onConfirm || null;
    overlay.classList.add('open');
  }

  function closeModal() {
    const overlay = document.getElementById('modal-overlay');
    if (overlay) overlay.classList.remove('open');
    modalCallback = null;
  }

  function initModal() {
    const overlay = document.getElementById('modal-overlay');
    const confBtn = document.getElementById('modal-confirm');
    const cancBtn = document.getElementById('modal-cancel');
    const closeBtn = document.getElementById('modal-close-btn');

    if (confBtn) {
      confBtn.addEventListener('click', () => {
        if (modalCallback) modalCallback();
        closeModal();
      });
    }

    if (cancBtn)  cancBtn.addEventListener('click', closeModal);
    if (closeBtn) closeBtn.addEventListener('click', closeModal);

    if (overlay) {
      overlay.addEventListener('click', e => {
        if (e.target === overlay) closeModal();
      });
    }

    // ESC key
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') closeModal();
    });
  }

  /* ══════════════════════════════════════════════════════════
     TOAST NOTIFICATIONS
  ══════════════════════════════════════════════════════════ */

  const iconMap = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };

  function toast(type, title, message, duration = 4000) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const id = 'toast-' + Date.now();
    const el = document.createElement('div');
    el.className = `toast ${type}`;
    el.id = id;
    el.innerHTML = `
      <span class="toast-icon">${iconMap[type] || 'ℹ️'}</span>
      <div class="toast-text">
        <div class="toast-title">${title}</div>
        ${message ? `<div class="toast-msg">${message}</div>` : ''}
      </div>
      <button class="toast-close" onclick="App.removeToast('${id}')">✕</button>`;

    container.appendChild(el);

    setTimeout(() => removeToast(id), duration);
  }

  function removeToast(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add('removing');
    setTimeout(() => el.remove(), 300);
  }

  /* ══════════════════════════════════════════════════════════
     GLOBAL UTILITIES
  ══════════════════════════════════════════════════════════ */

  function addActivity(text, color = 'gold') {
    if (typeof Dashboard !== 'undefined') Dashboard.addActivity(text, color);
  }

  /* ── Init ────────────────────────────────────────────────── */
  function init() {
    initModal();
    runSplash();
  }

  return {
    init,
    enterApp,
    toast,
    removeToast,
    showModal,
    closeModal,
    updateTopbarBotPill,
    addActivity,
  };

})();

/* ── Bootstrap ───────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => App.init());
