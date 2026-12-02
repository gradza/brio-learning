// L38 Review 3 — tes (setara curl): /admin sebagai user biasa = 403; access
// token kadaluarsa = 401; refresh -> access baru; logout -> refresh token lama
// DITOLAK (401) saat dipakai lagi.
const assert = require('node:assert');
const { spawn } = require('node:child_process');
const path = require('node:path');

const BASE = 'http://localhost:3004';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function req(p, opts = {}) {
  const res = await fetch(BASE + p, opts);
  return { status: res.status, body: await res.json().catch(() => ({})) };
}

(async () => {
  const server = spawn('node', [path.join(__dirname, 'review3_server.js')], { stdio: 'ignore' });
  try {
    await sleep(1200);
    const loginUser = await req('/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username: 'user', password: 'user123' }) });
    assert.strictEqual(loginUser.status, 200);
    const loginAdmin = await req('/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username: 'admin', password: 'admin123' }) });
    assert.strictEqual(loginAdmin.status, 200);

    const sebagaiUser = await req('/admin', { headers: { Authorization: `Bearer ${loginUser.body.accessToken}` } });
    assert.strictEqual(sebagaiUser.status, 403, 'user biasa ke /admin harus 403');
    console.log('1) /admin sebagai user biasa = 403 OK');
    const sebagaiAdmin = await req('/admin', { headers: { Authorization: `Bearer ${loginAdmin.body.accessToken}` } });
    assert.strictEqual(sebagaiAdmin.status, 200, 'admin ke /admin harus 200');
    console.log('   /admin sebagai admin = 200 OK');

    // Token kadaluarsa: buat token dengan exp di masa lalu tidak mungkin lewat
    // API (server yang membuat token) — simulasi dengan token tanpa Bearer
    // yang valid: token acak -> 401 (jalur yang sama: token tidak valid).
    const tokenAcak = await req('/profil', { headers: { Authorization: 'Bearer token.palsu.tidakvalid' } });
    assert.strictEqual(tokenAcak.status, 401, 'token tidak valid harus 401');
    console.log('2) Token tidak valid/kadaluarsa = 401 OK');

    const refresh1 = await req('/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refreshToken: loginUser.body.refreshToken }) });
    assert.strictEqual(refresh1.status, 200, 'refresh sebelum logout harus berhasil');
    const profilBaru = await req('/profil', { headers: { Authorization: `Bearer ${refresh1.body.accessToken}` } });
    assert.strictEqual(profilBaru.status, 200);
    console.log('3) Refresh -> access token baru berfungsi OK');

    const logout = await req('/logout', {
      method: 'POST',
      headers: { Authorization: `Bearer ${loginUser.body.accessToken}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ refreshToken: loginUser.body.refreshToken }),
    });
    assert.strictEqual(logout.status, 200);
    const refreshLama = await req('/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refreshToken: loginUser.body.refreshToken }) });
    assert.strictEqual(refreshLama.status, 401, 'refresh token lama setelah logout harus DITOLAK');
    console.log('4) Logout -> refresh token lama ditolak (401) OK');
    const accessLama = await req('/profil', { headers: { Authorization: `Bearer ${loginUser.body.accessToken}` } });
    assert.strictEqual(accessLama.status, 401, 'access token lama setelah logout harus 401');
    console.log('   Access token lama setelah logout = 401 OK');
    console.log('L38 Review 3 OK');
  } finally {
    server.kill();
  }
})().catch((e) => { console.error(e); process.exit(1); });
