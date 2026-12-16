/* ============================================================
   EISHERT BOT — knowledge.js
   Knowledge Centre: PDF upload UI, document list, AI insights
   ⚠ Frontend only — no real PDF processing in Prompt 1
   ============================================================ */

const Knowledge = (() => {

  let selectedDocId = null;

  /* ── Document list ───────────────────────────────────────── */
  function renderDocList() {
    const list = document.getElementById('doc-list');
    if (!list) return;

    list.innerHTML = DEMO.documents.map(doc => `
      <div class="doc-item ${selectedDocId === doc.id ? 'active' : ''}"
           data-doc-id="${doc.id}" role="button" tabindex="0">
        <div class="doc-icon">📄</div>
        <div class="doc-info">
          <div class="doc-name" title="${doc.name}">${doc.name}</div>
          <div class="doc-meta">${doc.size} · ${doc.pages} pages · ${doc.date}</div>
        </div>
        <div>
          <span class="doc-status ${doc.status}">${doc.status.charAt(0).toUpperCase() + doc.status.slice(1)}</span>
        </div>
      </div>`).join('');

    list.querySelectorAll('.doc-item').forEach(item => {
      item.addEventListener('click', () => selectDoc(parseInt(item.dataset.docId)));
      item.addEventListener('keydown', e => {
        if (e.key === 'Enter') selectDoc(parseInt(item.dataset.docId));
      });
    });
  }

  function selectDoc(id) {
    selectedDocId = id;
    renderDocList();
    renderDocDetail(id);
  }

  function renderDocDetail(id) {
    const doc    = DEMO.documents.find(d => d.id === id);
    const detail = document.getElementById('doc-detail-panel');
    if (!doc || !detail) return;

    detail.innerHTML = `
      <div class="card-header">
        <div class="card-title">
          <div class="card-title-icon red">📄</div>
          Document Detail
        </div>
        <button class="btn btn-danger btn-sm" onclick="Knowledge.deleteDoc(${doc.id})">🗑 Delete</button>
      </div>
      <div class="info-row"><span class="info-row-label">File Name</span><span class="info-row-value" style="max-width:220px;overflow:hidden;text-overflow:ellipsis;">${doc.name}</span></div>
      <div class="info-row"><span class="info-row-label">Size</span><span class="info-row-value">${doc.size}</span></div>
      <div class="info-row"><span class="info-row-label">Pages</span><span class="info-row-value">${doc.pages}</span></div>
      <div class="info-row"><span class="info-row-label">Uploaded</span><span class="info-row-value">${doc.date}</span></div>
      <div class="info-row">
        <span class="info-row-label">Status</span>
        <span class="doc-status ${doc.status}">${doc.status.charAt(0).toUpperCase() + doc.status.slice(1)}</span>
      </div>
      ${doc.status === 'processed' ? `
        <div style="margin-top:16px;">
          <div style="font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--text-muted);margin-bottom:10px;">Extracted Knowledge</div>
          ${DEMO.knowledgeInsights.slice(0, 3).map(ins => `
            <div class="knowledge-insight">
              <div class="insight-label">${ins.type}</div>
              <div class="insight-text">${ins.text}</div>
              <div class="insight-source" style="font-size:.74rem;color:var(--text-muted);margin-top:4px;">📌 ${ins.source}</div>
            </div>`).join('')}
        </div>` : `
        <div style="margin-top:16px;padding:16px;background:var(--gold-dim);border:1px solid var(--border-gold);border-radius:var(--radius-md);font-size:.86rem;color:var(--gold);">
          ⏳ ${doc.status === 'processing' ? 'Document is currently being processed by the AI knowledge engine.' : 'Document is queued for processing.'}
          <br><span style="color:var(--text-muted);font-size:.8rem;">Real extraction will be implemented in Prompt 2.</span>
        </div>`}
      <div class="demo-badge mt-16">📚 DEMO — PDF extraction requires backend (Prompt 2)</div>`;
  }

  /* ── Delete doc ──────────────────────────────────────────── */
  function deleteDoc(id) {
    const doc = DEMO.documents.find(d => d.id === id);
    if (!doc) return;
    App.showModal({
      title: '🗑 Delete Document',
      body: `<p>Are you sure you want to delete <strong>${doc.name}</strong>?</p>
             <p class="mt-8" style="color:var(--text-muted);font-size:.84rem;">Any knowledge extracted from this document will also be removed.</p>`,
      confirmText: 'Delete',
      confirmClass: 'btn-danger',
      onConfirm: () => {
        const idx = DEMO.documents.findIndex(d => d.id === id);
        if (idx !== -1) DEMO.documents.splice(idx, 1);
        selectedDocId = null;
        renderDocList();
        const detail = document.getElementById('doc-detail-panel');
        if (detail) detail.innerHTML = `<div class="empty-state"><div class="empty-state-icon">📄</div><div class="empty-state-title">Select a document</div><div class="empty-state-text">Click a document on the left to view its details and extracted knowledge.</div></div>`;
        App.toast('success', 'Document Deleted', `${doc.name} has been removed.`);
      },
    });
  }

  /* ── Upload zone ─────────────────────────────────────────── */
  function initUploadZone() {
    const zone  = document.getElementById('upload-zone');
    const input = document.getElementById('pdf-file-input');
    if (!zone || !input) return;

    zone.addEventListener('click', () => input.click());
    zone.addEventListener('keydown', e => { if (e.key === 'Enter') input.click(); });

    zone.addEventListener('dragover', e => {
      e.preventDefault();
      zone.classList.add('drag-over');
    });

    zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));

    zone.addEventListener('drop', e => {
      e.preventDefault();
      zone.classList.remove('drag-over');
      const files = Array.from(e.dataTransfer.files).filter(f => f.type === 'application/pdf');
      if (files.length) handleFiles(files);
      else App.toast('error', 'Invalid File', 'Only PDF files are accepted.');
    });

    input.addEventListener('change', () => {
      const files = Array.from(input.files).filter(f => f.type === 'application/pdf');
      if (files.length) handleFiles(files);
      input.value = '';
    });
  }

  function handleFiles(files) {
    files.forEach(file => {
      const newDoc = {
        id:     DEMO.documents.length + Math.floor(Math.random() * 1000),
        name:   file.name,
        size:   (file.size / 1048576).toFixed(1) + ' MB',
        date:   new Date().toISOString().split('T')[0],
        status: 'pending',
        pages:  0,
      };
      DEMO.documents.unshift(newDoc);
      App.toast('info', 'Document Uploaded', `${file.name} added to the queue.`);

      // Simulate status change
      setTimeout(() => {
        newDoc.status = 'processing';
        renderDocList();
        App.toast('info', 'Processing Started', `AI is extracting knowledge from ${file.name}`);
      }, 2000);
    });
    renderDocList();
  }

  /* ── Insights panel ──────────────────────────────────────── */
  function renderInsights() {
    const container = document.getElementById('knowledge-insights');
    if (!container) return;

    const typeIcons = { Strategy: '📐', Pattern: '📊', Risk: '🛡️', Insight: '💡' };
    container.innerHTML = DEMO.knowledgeInsights.map(ins => `
      <div class="knowledge-insight">
        <div class="insight-label">${typeIcons[ins.type] || '📌'} ${ins.type}</div>
        <div class="insight-text">${ins.text}</div>
        <div style="font-size:.74rem;color:var(--text-muted);margin-top:4px;">📌 ${ins.source}</div>
      </div>`).join('');
  }

  /* ── Stats bar ───────────────────────────────────────────── */
  function renderKnowledgeStats() {
    const processed = DEMO.documents.filter(d => d.status === 'processed').length;
    const total     = DEMO.documents.length;
    const fields = {
      'kc-total-docs':      total,
      'kc-processed-docs':  processed,
      'kc-total-insights':  DEMO.knowledgeInsights.length,
      'kc-total-pages':     DEMO.documents.reduce((a, d) => a + d.pages, 0),
    };
    Object.entries(fields).forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    });
  }

  /* ── Init ────────────────────────────────────────────────── */
  function init() {
    renderDocList();
    renderInsights();
    renderKnowledgeStats();
    initUploadZone();
  }

  return { init, deleteDoc };

})();
