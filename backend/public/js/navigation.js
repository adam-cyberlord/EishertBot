/* ============================================================
   EISHERT BOT — navigation.js
   Sidebar nav, mobile drawer, page routing, topbar
   ============================================================ */

const Navigation = (() => {

  const PAGES = [
    { id: 'dashboard',       label: 'Dashboard',              icon: '⬛', section: 'main' },
    { id: 'ai-trading',      label: 'AI Trading',             icon: '🤖', section: 'trading' },
    { id: 'manual-trading',  label: 'Manual Trading',         icon: '📊', section: 'trading' },
    { id: 'market-scanner',  label: 'Market Scanner',         icon: '🔍', section: 'market' },
    { id: 'candlestick',     label: 'Candlestick Intelligence',icon: '📈', section: 'market' },
    { id: 'strategy-lab',    label: 'Strategy Laboratory',    icon: '🧪', section: 'market' },
    { id: 'knowledge',       label: 'Knowledge Centre',       icon: '📚', section: 'tools' },
    { id: 'payments',        label: 'Eishert Payments',       icon: '💳', section: 'tools' },
    { id: 'risk',            label: 'Risk Management',        icon: '🛡️', section: 'finance' },
    { id: 'trade-history',   label: 'Trade History',          icon: '🗂️', section: 'finance' },
    { id: 'reports',         label: 'AI Reports',             icon: '📋', section: 'finance' },
    { id: 'settings',        label: 'Settings',               icon: '⚙️', section: 'system' },
  ];

  const SECTION_LABELS = {
    main:    'Overview',
    trading: 'Trading',
    market:  'Market Analysis',
    tools:   'Tools',
    finance: 'Finance',
    system:  'System',
  };

  let currentPage = 'dashboard';
  let sidebarCollapsed = false;
  let mobileOpen = false;

  /* ── Build sidebar HTML ──────────────────────────────────── */
  function buildSidebar() {
    const nav = document.getElementById('sidebar-nav');
    if (!nav) return;

    let currentSection = null;
    let html = '';

    PAGES.forEach(page => {
      if (page.section !== currentSection) {
        currentSection = page.section;
        html += `<div class="nav-section-label">${SECTION_LABELS[currentSection]}</div>`;
      }

      const badge = page.id === 'ai-trading' ? '<span class="nav-badge">LIVE</span>' : '';
      html += `
        <div class="nav-item" data-page="${page.id}" role="button" tabindex="0" aria-label="${page.label}">
          <span class="nav-icon">${page.icon}</span>
          <span class="nav-label">${page.label}</span>
          ${badge}
        </div>`;
    });

    nav.innerHTML = html;

    // Attach click events
    nav.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => navigateTo(item.dataset.page));
      item.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') navigateTo(item.dataset.page);
      });
    });
  }

  /* ── Navigate to page ────────────────────────────────────── */
  function navigateTo(pageId) {
    if (!document.getElementById(`page-${pageId}`)) return;

    // Update active nav item
    document.querySelectorAll('.nav-item').forEach(el => {
      el.classList.toggle('active', el.dataset.page === pageId);
    });

    // Show correct page section
    document.querySelectorAll('.page-section').forEach(el => {
      el.classList.remove('active');
    });
    const target = document.getElementById(`page-${pageId}`);
    if (target) target.classList.add('active');

    // Update topbar page title
    const page = PAGES.find(p => p.id === pageId);
    const titleEl = document.getElementById('topbar-page-title');
    if (titleEl && page) titleEl.textContent = page.label;

    currentPage = pageId;

    // Close mobile sidebar after navigation
    if (mobileOpen) closeMobileSidebar();

    // Trigger page-specific init
    window.dispatchEvent(new CustomEvent('pageChanged', { detail: { page: pageId } }));
  }

  /* ── Sidebar collapse (desktop) ─────────────────────────── */
  function toggleSidebar() {
    sidebarCollapsed = !sidebarCollapsed;
    const sidebar = document.getElementById('sidebar');
    const content = document.getElementById('main-content');
    sidebar.classList.toggle('collapsed', sidebarCollapsed);
    content.classList.toggle('sidebar-collapsed', sidebarCollapsed);

    const btn = document.getElementById('sidebar-toggle-btn');
    if (btn) btn.textContent = sidebarCollapsed ? '▶' : '◀';
  }

  /* ── Mobile sidebar ──────────────────────────────────────── */
  function openMobileSidebar() {
    mobileOpen = true;
    document.getElementById('sidebar').classList.add('mobile-open');
    const overlay = document.getElementById('sidebar-overlay');
    if (overlay) overlay.classList.add('visible');
    document.body.style.overflow = 'hidden';
  }

  function closeMobileSidebar() {
    mobileOpen = false;
    document.getElementById('sidebar').classList.remove('mobile-open');
    const overlay = document.getElementById('sidebar-overlay');
    if (overlay) overlay.classList.remove('visible');
    document.body.style.overflow = '';
  }

  /* ── Notification panel ──────────────────────────────────── */
  function toggleNotificationPanel() {
    const panel = document.getElementById('notification-panel');
    if (panel) panel.classList.toggle('open');
  }

  function closeNotificationPanel() {
    const panel = document.getElementById('notification-panel');
    if (panel) panel.classList.remove('open');
  }

  /* ── Populate notifications ──────────────────────────────── */
  function renderNotifications() {
    const list = document.getElementById('notif-list');
    if (!list) return;

    const iconMap = { success: '✅', info: 'ℹ️', warning: '⚠️', danger: '🚨' };
    const classMap = { success: 'type-success', info: 'type-info', warning: 'type-warning', danger: 'type-danger' };

    // Map backend notification types to display categories
    const typeFor = (ntype) => {
      if (['trade_executed','take_profit','payment_received','bot_started'].includes(ntype)) return 'success';
      if (['trade_rejected','stop_loss','payment_failed'].includes(ntype)) return 'danger';
      if (['risk_limit','exchange_disconnected','bot_stopped'].includes(ntype)) return 'warning';
      return 'info';
    };

    list.innerHTML = DEMO.notifications.map(n => `
      <div class="notif-item ${n.read ? '' : 'unread'}" data-notif-id="${n.id || ''}">
        <div class="notif-icon ${classMap[n.type]}">${iconMap[n.type]}</div>
        <div class="notif-body">
          <div class="notif-title">${n.title}</div>
          <div class="notif-msg">${n.message}</div>
          <div class="notif-time">${n.time}</div>
        </div>
        ${!n.read ? `<button class="btn btn-ghost btn-sm notif-mark-read" data-notif-id="${n.id}" title="Mark as read">✓</button>` : ''}
      </div>`).join('');

    // Mark-as-read buttons
    list.querySelectorAll('.notif-mark-read').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.stopPropagation();
        const id = btn.dataset.notifId;
        // Optimistically update UI
        const item = DEMO.notifications.find(n => String(n.id) === String(id));
        if (item) item.read = true;
        renderNotifications();
        await NotificationsAPI.markRead(id);
      });
    });

    // Update badge count
    const unread = DEMO.notifications.filter(n => !n.read).length;
    const badge = document.getElementById('notif-count');
    if (badge) badge.textContent = unread;
  }

  /* ── Load live notifications from backend ─────────────────── */
  async function loadLiveNotifications() {
    const data = await NotificationsAPI.getAll(false);
    if (!data || !data.notifications || data.notifications.length === 0) return;

    const iconMap = { success: '✅', info: 'ℹ️', warning: '⚠️', danger: '🚨' };
    const typeFor = (ntype) => {
      if (['trade_executed','take_profit','payment_received','bot_started'].includes(ntype)) return 'success';
      if (['trade_rejected','stop_loss','payment_failed'].includes(ntype)) return 'danger';
      if (['risk_limit','exchange_disconnected','bot_stopped'].includes(ntype)) return 'warning';
      return 'info';
    };

    DEMO.notifications = data.notifications.map(n => ({
      id:      n.id,
      type:    typeFor(n.ntype),
      title:   n.title,
      message: n.message,
      time:    n.created_at ? new Date(n.created_at).toLocaleString() : '',
      read:    n.is_read,
    }));
    renderNotifications();
  }

  /* ── Init ────────────────────────────────────────────────── */
  function init() {
    buildSidebar();
    renderNotifications();

    // Load real notifications from backend (falls back to DEMO silently)
    loadLiveNotifications();
    // Refresh notification badge every 60s
    if (window._notifInterval) clearInterval(window._notifInterval);
    window._notifInterval = setInterval(loadLiveNotifications, 60_000);

    // Sidebar toggle button
    const toggleBtn = document.getElementById('sidebar-toggle-btn');
    if (toggleBtn) toggleBtn.addEventListener('click', toggleSidebar);

    // Mobile menu button
    const mobileBtn = document.getElementById('mobile-menu-btn');
    if (mobileBtn) mobileBtn.addEventListener('click', openMobileSidebar);

    // Sidebar overlay (close on click)
    const overlay = document.getElementById('sidebar-overlay');
    if (overlay) overlay.addEventListener('click', closeMobileSidebar);

    // Notification button
    const notifBtn = document.getElementById('notif-btn');
    if (notifBtn) notifBtn.addEventListener('click', toggleNotificationPanel);

    // Close notification panel
    const notifClose = document.getElementById('notif-panel-close');
    if (notifClose) notifClose.addEventListener('click', closeNotificationPanel);

    // Close notification panel when clicking outside
    document.addEventListener('click', e => {
      const panel = document.getElementById('notification-panel');
      const btn   = document.getElementById('notif-btn');
      if (panel && panel.classList.contains('open')) {
        if (!panel.contains(e.target) && e.target !== btn && !btn?.contains(e.target)) {
          closeNotificationPanel();
        }
      }
    });

    // Start on dashboard
    navigateTo('dashboard');
  }

  return { init, navigateTo, toggleSidebar, renderNotifications };

})();
