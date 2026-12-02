// L36 — verifikasi logika fetch di Node (fetch bawaan Node 24), karena halaman
// HTML butuh browser. Menguji pola yang sama dengan r1_app.js: loading -> fetch ->
// tampilkan nama+email -> error handling (URL salah harus masuk catch).
async function ambilPengguna(url) {
  console.log('Memuat...');
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Gagal memuat data (HTTP ${res.status})`);
    const data = await res.json();
    return data.map((u) => `${u.name} — ${u.email}`);
  } catch (err) {
    return { error: `Terjadi error: ${err.message}` };
  }
}

const assert = require('node:assert');
(async () => {
  const ok = await ambilPengguna('https://jsonplaceholder.typicode.com/users');
  assert(Array.isArray(ok) && ok.length === 10, 'harus 10 pengguna');
  assert.ok(ok[0].includes('Leanne Graham'), 'pengguna pertama Leanne Graham');
  console.log('Sukses, 10 pengguna, contoh:', ok[0]);
  const gagal = await ambilPengguna('https://jsonplaceholder.typicode.com/rota-salah-xyz');
  assert.ok(gagal.error, 'URL salah harus menghasilkan error');
  console.log('Error path OK:', gagal.error);
  // Cek statis halaman: ada teks Memuat, elemen error, dan pemakaian fetch+await
  const fs = require('node:fs');
  const path = require('node:path');
  const html = fs.readFileSync(path.join(__dirname, 'r1_pengguna.html'), 'utf8');
  const js = fs.readFileSync(path.join(__dirname, 'r1_app.js'), 'utf8');
  assert.ok(html.includes('Memuat...') && html.includes('id="error"'));
  assert.ok(js.includes('await fetch(') && js.includes('try {') && js.includes('catch'));
  console.log('L36 OK: fetch + loading + error handling terverifikasi');
})();
