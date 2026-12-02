// L36 Review 3 — verifikasi logika di Node: fetch per pengguna, hasil kosong,
// error 404 via response.ok, dan cek statis app.js (finally, disabled, Coba Lagi).
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

async function ambilJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Gagal memuat data (HTTP ${res.status})`);
  return res.json();
}

(async () => {
  const posts1 = await ambilJson('https://jsonplaceholder.typicode.com/posts?userId=1');
  assert.strictEqual(posts1.length, 10, 'pengguna 1 punya 10 postingan');
  assert.ok(posts1.every((p) => p.userId === 1));
  console.log('Pengguna 1: 10 postingan, semua userId=1');
  const posts2 = await ambilJson('https://jsonplaceholder.typicode.com/posts?userId=2');
  assert.strictEqual(posts2.length, 10);
  assert.notDeepStrictEqual(posts1[0].id, posts2[0].id, 'ganti pengguna -> data berbeda');
  console.log('Pengguna 2: 10 postingan (berbeda dari pengguna 1)');
  const kosong = await ambilJson('https://jsonplaceholder.typicode.com/posts?userId=999');
  assert.deepStrictEqual(kosong, []);
  console.log('Pengguna 999: 0 postingan -> tampil "Tidak ada postingan untuk pengguna ini."');
  try {
    await ambilJson('https://jsonplaceholder.typicode.com/postingan-salah');
    assert.fail('harus error');
  } catch (e) {
    assert.ok(e.message.includes('HTTP 404'));
    console.log('Error path OK:', e.message, '-> tampil pesan error + tombol Coba Lagi');
  }
  const js = fs.readFileSync(path.join(__dirname, 'review3_app.js'), 'utf8');
  const html = fs.readFileSync(path.join(__dirname, 'review3_postingan.html'), 'utf8');
  assert.ok(js.includes('finally'), 'loading disembunyikan di finally');
  assert.ok(js.includes('disabled = true') && js.includes('disabled = false'), 'tombol dinonaktifkan saat memuat');
  assert.ok(js.includes('Tidak ada postingan untuk pengguna ini.'));
  assert.ok(html.includes('Coba Lagi'));
  assert.ok(js.includes("statusEl.textContent = 'Memuat postingan...'"));
  console.log('L36 Review 3 OK');
})().catch((e) => { console.error(e); process.exit(1); });
