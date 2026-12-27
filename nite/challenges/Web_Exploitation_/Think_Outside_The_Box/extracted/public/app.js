async function api(path, options = {}) {
  const res = await fetch(path, { credentials: 'include', ...options });
  const text = await res.text();
  let data = text;
  try { data = JSON.parse(text); } catch (e) { /* plain text response */ }
  return { status: res.status, data };
}

function qs(id) { return document.getElementById(id); }

const page = document.body.dataset.page;

if (page === 'login') {
  qs('form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const r = await api('/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: qs('username').value, password: qs('password').value }),
    });
    const out = qs('out');

    if (r.status === 200) {
        out.textContent = 'Login successful.';

        const dest = new URLSearchParams(location.search).get('redirect') || '/boxes.html';
        const note = document.createElement('p');
        note.innerHTML = `Logged in. <a href="${dest}">Continue</a>`;
        out.after(note);
    } else {
        out.textContent = r.data?.error || 'Login failed.';
    }
  });
}

if (page === 'register') {
  qs('form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const r = await api('/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: qs('username').value, password: qs('password').value }),
    });
    qs('out').textContent = JSON.stringify(r, null, 2);
    if (r.status === 200) location.href = '/login.html';
  });
}

if (page === 'boxes') {
  async function whoAmI() {
    const r = await api('/user');
    qs('identity').textContent = r.status === 200
      ? `Logged in as: ${r.data.user.username} (id ${r.data.user.id})`
      : 'Not logged in';
    return r;
  }

  async function refreshBank() {
    const r = await api('/getBoxData');
    if (r.status === 200) {
      for (const b of r.data.boxes) {
        const el = qs('box-' + b.boxId);
        if (el) el.querySelector('.box-state').textContent = b.isSet ? 'SET' : 'EMPTY';
      }
    } else {
      qs('identity').textContent = 'Not logged in';
    }
    return r;
  }

  qs('store_form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const r = await api('/storeBox', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ boxId: Number(qs('store_id').value), boxValue: qs('store_value').value }),
    });
    alert(JSON.stringify(r.data));
    await refreshBank();
  });

  qs('unset_form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const r = await api('/unsetBox', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ boxId: Number(qs('unset_id').value) }),
    });
    alert(JSON.stringify(r.data));
    await refreshBank();
  });

  qs('read_form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const r = await api('/readBoxData', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ boxId: Number(qs('read_id').value), password: qs('read_password').value }),
    });
    qs('read_out').textContent = JSON.stringify(r.data, null, 2);
  });

  qs('integrity').addEventListener('click', async () => {
    const log = qs('flow_out');
    log.textContent = '';
    const step = (s) => { log.textContent += s + '\n'; };

    const u = await whoAmI();
    step(`[/user]          -> ${u.status} ${JSON.stringify(u.data)}`);
    if (u.status !== 200 || !u.data.user.isAdmin) {
      step('Identity check failed. This action requires an administrator.');
      return;
    }

    const d = await refreshBank();
    step(`[/getBoxData]    -> ${d.status} ${JSON.stringify(d.data)}`);
    const missing = (d.data.boxes || []).filter(b => !b.isSet).map(b => b.boxId);
    if (!missing.length) {
      step('All boxes intact.');
      return;
    }
    step(`missing boxes: [${missing.join(', ')}] - restoring defaults`);

    const def = await api('/boxDefaults');
    step(`[/boxDefaults]   -> ${def.status}`);
    if (def.status !== 200) {
      step('Could not load defaults.');
      return;
    }
    const byId = {};
    for (const dft of def.data.defaults) byId[dft.boxId] = dft.boxValue;

    for (const boxId of missing) {
      const s = await api('/storeBox', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ boxId, boxValue: byId[boxId] }),
      });
      step(`[/storeBox]      -> ${s.status} ${JSON.stringify(s.data)} (boxId ${boxId})`);
    }
    await refreshBank();
    step('done.');
  });

  qs('admin_url_form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const out = qs('admin_url_out');
    const r = await api('/sendAdminURL', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: qs('admin_url').value }),
    });
    out.textContent = `${r.status} ${typeof r.data === 'string' ? r.data : JSON.stringify(r.data)}`;
  });

  whoAmI().then(refreshBank);
}
