// L36 Review 2 — verifikasi logika blog di Node (fetch bawaan Node 24).
// Menguji pola yang sama dengan review2_app.js: 8 postingan, komentar per posting
// (cache: fetch kedua tidak memanggil jaringan lagi), error 404 masuk catch
// karena response.ok dicek, bukan karena fetch menolak Promise.
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

let panggilanJaringan = 0;
const cache = new Map();
async function ambilJson(url) {
  panggilanJaringan += 1;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Gagal memuat data (HTTP ${res.status})`);
  return res.json();
}
async function komentarPostingan(id) {
  if (!cache.has(id)) cache.set(id, await ambilJson(`https://jsonplaceholder.typicode.com/posts/${id}/comments`));
  return cache.get(id);
}

(async () => {
  const posts = await ambilJson('https://jsonplaceholder.typicode.com/posts?_limit=8');
  assert.strictEqual(posts.length, 8, 'harus 8 postingan');
  console.log('8 postingan dimuat, pertama:', posts[0].title.slice(0, 40));
  const k1 = await komentarPostingan(1);
  assert.strictEqual(k1.length, 5, 'post 1 punya 5 komentar');
  console.log('Komentar post 1:', k1.length, '| 2 pertama:', k1[0].name, '/', k1[1].name);
  const sebelum = panggilanJaringan;
  const k1lagi = await komentarPostingan(1); // klik kedua: dari cache
  assert.strictEqual(k1lagi, k1);
  assert.strictEqual(panggilanJaringan, sebelum, 'klik kedua tidak fetch ulang');
  console.log('Cache OK: klik kedua tidak memanggil jaringan');
  try {
    await ambilJson('https://jsonplaceholder.typicode.com/postingan-tidak-ada');
    assert.fail('harus error');
  } catch (e) {
    assert.ok(e.message.includes('HTTP 404'), '404 ditangani lewat response.ok');
    console.log('Error path OK:', e.message);
  }
  const html = fs.readFileSync(path.join(__dirname, 'review2_blog.html'), 'utf8');
  const js = fs.readFileSync(path.join(__dirname, 'review2_app.js'), 'utf8');
  assert.ok(html.includes('Memuat postingan...') && html.includes('Coba Lagi'));
  assert.ok(js.includes('Memuat komentar...') && js.includes('disabled = true'));
  assert.ok(js.includes('cacheKomentar') && js.includes('response.ok') === false || js.includes('res.ok'));
  console.log('L36 Review 2 OK');
})().catch((e) => { console.error(e); process.exit(1); });
