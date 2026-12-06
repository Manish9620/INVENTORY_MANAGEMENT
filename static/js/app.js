function stockpilot() {
  return {
    modal: null, err: '', busy: false,
    product: { name: '', sku: '', category_id: '', supplier_id: '', stock: 0, reorder_level: 10, price: 0 },
    po: { supplier_id: '', product_id: '', quantity: 10, unit_cost: '' },
    so: { customer_id: '', product_id: '', quantity: 1 },
    mv: { product_id: '', quantity: 1 },
    open(m) { this.err = ''; this.modal = m; },
    createPO(p) {
      this.po = { supplier_id: p.supplier_id || '', product_id: p.id, quantity: Math.max(p.reorder * 2 - p.stock, 1), unit_cost: '' };
      this.open('po');
    },
    async send(url, body) {
      this.busy = true; this.err = '';
      try {
        const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
        if (r.status === 401) { location.href = '/login'; return; }
        const data = await r.json();
        if (!r.ok) { this.err = data.error || 'Something went wrong'; this.busy = false; return; }
        location.reload();
      } catch (e) { this.err = 'Network error'; this.busy = false; }
    },
    move(type) { this.send('/stock/move', { ...this.mv, type }); },
  };
}

// Reusable page component: search box, "New …" modal form, and row actions (Delete, Mark received…)
function crud(defaults, url, reload = true) {
  return {
    open: false, err: '', ok: false, busy: false, q: '', form: { ...defaults },
    async call(u, body, method = 'POST') {
      this.busy = true; this.err = ''; this.ok = false;
      try {
        const r = await fetch(u, { method, headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined });
        if (r.status === 401) { location.href = '/login'; return; }
        const d = await r.json().catch(() => ({}));
        if (!r.ok) { this.err = d.error || 'Something went wrong'; this.busy = false; return; }
        if (reload) location.reload(); else { this.busy = false; this.ok = true; }
      } catch (e) { this.err = 'Network error'; this.busy = false; }
    },
    save() { return this.call(url, this.form); },
    act(u, method = 'POST', msg = null) { if (msg && !confirm(msg)) return; return this.call(u, null, method); },
  };
}
