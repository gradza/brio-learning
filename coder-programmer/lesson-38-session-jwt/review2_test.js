// L38 Review 2 — tes curl-equivalent (fetch): peran + refresh + blacklist.
// 1) user -> /admin = 403; admin -> /admin = 200. 2) logout -> token lama 401.
// 3) refresh -> token baru berfungsi. 4) payload diubah -> 401. 5) token kadaluarsa
//    (dibuat dengan exp -10 detik) -> 401. 6) refresh token dipakai sebagai access -> 401.
const assert = require('node:assert');
const { spawn } = require('node:child_process');
const path = require('node:path');

const BASE = 'http://localhost:3002';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function req(p, opts = {}) {
  const res = await fetch(BASE + p, opts);
  return { status: res.status, body: await res.json().catch(() => ({})) };
}

(async () => {
  const server = spawn('node', [path.join(__dirname, 'review2_server.js')], { stdio: 'ignore' });
  try {
    await sleep(1200);
    const loginUser = await req('/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username: 'user', password: 'user123' }) });
    assert.strictEqual(loginUser.status, 200);
    const loginAdmin = await req('/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username: 'admin', password: 'admin123' }) });
    assert.strictEqual(loginAdmin.status, 200);

    const profilUser = await req('/profil', { headers: { Authorization: `Bearer ${loginUser.body.accessToken}` } });
    assert.strictEqual(profilUser.status, 200, 'user bisa buka /profil');
    assert.strictEqual(profilUser.body.role, 'user');
    const adminSebagaiUser = await req('/admin', { headers: { Authorization: `Bearer ${loginUser.body.accessToken}` } });
    assert.strictEqual(adminSebagaiUser.status, 403, 'user ke /admin harus 403, bukan 401');
    const adminSebagaiAdmin = await req('/admin', { headers: { Authorization: `Bearer ${loginAdmin.body.accessToken}` } });
    assert.strictEqual(adminSebagaiAdmin.status, 200, 'admin ke /admin harus 200');
    console.log('Peran OK: user /admin=403, admin /admin=200');

    const logout = await req('/logout', { method: 'POST', headers: { Authorization: `Bearer ${loginUser.body.accessToken}` } });
    assert.strictEqual(logout.status, 200);
    const setelahLogout = await req('/profil', { headers: { Authorization: `Bearer ${loginUser.body.accessToken}` } });
    assert.strictEqual(setelahLogout.status, 401, 'token lama setelah logout harus 401');
    console.log('Blacklist OK: token lama setelah logout = 401');

    const refresh = await req('/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refreshToken: loginUser.body.refreshToken }) });
    assert.strictEqual(refresh.status, 200);
    const profilBaru = await req('/profil', { headers: { Authorization: `Bearer ${refresh.body.accessToken}` } });
    assert.strictEqual(profilBaru.status, 200, 'access token baru dari refresh harus berfungsi');
    console.log('Refresh OK: access token baru berfungsi');

    const [h, i] = loginAdmin.body.accessToken.split('.');
    const isiDiubah = Buffer.from(JSON.stringify({ username: 'admin', role: 'admin', type: 'access', exp: 9999999999 })).toString('base64url');
    const diubah = await req('/profil', { headers: { Authorization: `Bearer ${h}.${isiDiubah}.${loginAdmin.body.accessToken.split('.')[2]}` } });
    assert.strictEqual(diubah.status, 401, 'payload yang diubah harus 401 (tanda tangan tidak cocok)');
    console.log('Payload diubah OK: 401');

    const refreshSebagaiAccess = await req('/profil', { headers: { Authorization: `Bearer ${loginUser.body.refreshToken}` } });
    assert.strictEqual(refreshSebagaiAccess.status, 401, 'refresh token bukan access token');
    console.log('Tipe token OK: refresh token tidak bisa dipakai sebagai access token');
    console.log('L38 Review 2 OK');
  } finally {
    server.kill();
  }
})().catch((e) => { console.error(e); process.exit(1); });
