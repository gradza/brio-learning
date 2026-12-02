// L48 Review 2 — 2 integration test untuk POST /ongkir.
// 1) Tarif diambil dengan benar dari database (TARIF_DB) -> 200 + ongkir benar.
// 2) Layanan tidak tersedia (kilat) -> 400 + pesan error yang tepat.
//    Layanan tidak dikenal sama sekali -> 400 juga (bukan 500).
const assert = require('node:assert');
const { spawn } = require('node:child_process');
const path = require('node:path');

const BASE = 'http://localhost:3003';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function postOngkir(body) {
  const res = await fetch(`${BASE}/ongkir`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  return { status: res.status, body: await res.json() };
}

(async () => {
  const server = spawn('node', [path.join(__dirname, 'review2_server.js')], { stdio: 'ignore' });
  try {
    await sleep(1200);
    // 1) Tarif dari database: reguler 2 kg / 10 km = 10000 + 4000 + 5000 = 19000
    const ok = await postOngkir({ berat: 2, jarak: 10, layanan: 'reguler' });
    assert.strictEqual(ok.status, 200, `harus 200, dapat ${ok.status}`);
    assert.strictEqual(ok.body.ongkir, 19000, 'ongkir harus sesuai tarif DB');
    console.log('Integration 1 OK: POST /ongkir reguler -> 200, ongkir Rp19.000');
    // 2) Layanan tidak tersedia
    const tidakTersedia = await postOngkir({ berat: 2, jarak: 10, layanan: 'kilat' });
    assert.strictEqual(tidakTersedia.status, 400);
    assert.ok(tidakTersedia.body.error.includes('tidak tersedia'), 'pesan error harus jelas');
    console.log('Integration 2 OK: POST /ongkir kilat -> 400, "sedang tidak tersedia"');
    const tidakDikenal = await postOngkir({ berat: 2, jarak: 10, layanan: 'jet' });
    assert.strictEqual(tidakDikenal.status, 400);
    console.log('Integration 3 OK: layanan tidak dikenal -> 400 (bukan 500)');
    console.log('L48 Review 2 — integration test: 2/2 LOLOS (+1 bonus)');
  } finally {
    server.kill();
  }
})().catch((e) => { console.error(e); process.exit(1); });
