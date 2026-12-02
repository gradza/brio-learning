// L48 — 1 integration test: endpoint POST /total memakai hitungTotal + HTTP
// (tengah piramida: menguji kerja sama antar bagian)
const { test } = require('node:test');
const assert = require('node:assert');
const { server } = require('../r1_server.js');

test('POST /total mengembalikan total yang benar', async () => {
  await new Promise((r) => server.listen(0, r));
  const port = server.address().port;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/total`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items: [{ harga: 50000, jumlah: 2 }, { harga: 10000, jumlah: 1 }] }),
    });
    assert.strictEqual(res.status, 200);
    const data = await res.json();
    assert.strictEqual(data.total, 110000);
  } finally {
    server.close();
  }
});

test('POST /total dengan body salah -> 400', async () => {
  await new Promise((r) => server.listen(0, r));
  const port = server.address().port;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/total`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items: 'bukan-array' }),
    });
    assert.strictEqual(res.status, 400);
  } finally {
    server.close();
  }
});
