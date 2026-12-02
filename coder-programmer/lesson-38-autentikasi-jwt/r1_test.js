// L38 — uji endpoint login + profil: tanpa token, token salah, token benar.
// Menjalankan server r1_server.js di port acak lalu mengujinya dengan fetch Node.
const { server } = require('./r1_server.js');
const assert = require('node:assert');

(async () => {
  await new Promise((r) => server.listen(0, r));
  const port = server.address().port;
  const base = `http://127.0.0.1:${port}`;

  // 1) Tanpa token -> 401
  let res = await fetch(`${base}/profil`);
  assert.strictEqual(res.status, 401);
  console.log('Tanpa token ->', res.status, await res.text());

  // 2) Login salah -> 401
  res = await fetch(`${base}/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: '[EMAIL-REDACTED]', kataSandi: 'salah' }),
  });
  assert.strictEqual(res.status, 401);
  console.log('Login salah ->', res.status);

  // 3) Login benar -> 200 + token (3 bagian header.payload.signature)
  res = await fetch(`${base}/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: '[EMAIL-REDACTED]', kataSandi: 'rahasia123' }),
  });
  assert.strictEqual(res.status, 200);
  const { token } = await res.json();
  assert.strictEqual(token.split('.').length, 3);
  console.log('Login benar -> token diterima, 3 bagian OK');

  // 4) Token salah (diubah 1 karakter) -> 401 (signature tidak cocok)
  const tokenRusak = token.slice(0, -1) + (token.endsWith('A') ? 'B' : 'A');
  res = await fetch(`${base}/profil`, { headers: { Authorization: `Bearer ${tokenRusak}` } });
  assert.strictEqual(res.status, 401);
  console.log('Token rusak ->', res.status, '(signature menolak)');

  // 5) Token benar -> 200 + profil
  res = await fetch(`${base}/profil`, { headers: { Authorization: `Bearer ${token}` } });
  assert.strictEqual(res.status, 200);
  const profil = await res.json();
  assert.strictEqual(profil.email, '[EMAIL-REDACTED]');
  console.log('Token benar ->', res.status, JSON.stringify(profil));

  server.close();
  console.log('L38 OK: login + profil (tanpa token / token salah / token benar) lolos');
})().catch((e) => { server.close(); console.error(e); process.exit(1); });
