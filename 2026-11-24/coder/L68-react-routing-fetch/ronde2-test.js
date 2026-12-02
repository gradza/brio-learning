// L68 Ronde 2 — latihan BARU: halaman daftar + detail + 404 + loading state + cari nama
const assert = require('assert');
async function main() {
  // route matching sederhana (seperti Routes React Router)
  const routes = [
    { path: '/', name: 'daftar' },
    { path: '/pengguna/:id', name: 'detail' },
  ];
  const match = (p) => {
    if (p === '/') return { name: 'daftar', params: {} };
    const m = p.match(/^\/pengguna\/(\d+)$/);
    if (m) return { name: 'detail', params: { id: m[1] } };
    return { name: 'notfound', params: {} };
  };
  assert.strictEqual(match('/').name, 'daftar');
  assert.deepStrictEqual(match('/pengguna/7').params, { id: '7' });
  assert.strictEqual(match('/tidak-ada').name, 'notfound');
  console.log('Routing: / -> daftar, /pengguna/7 -> detail id=7, /tidak-ada -> 404. OK');
  // cari nama di daftar (fitur baru ronde 2)
  const daftar = await (await fetch('https://jsonplaceholder.typicode.com/users')).json();
  const cari = (q) => daftar.filter((u) => u.name.toLowerCase().includes(q.toLowerCase()));
  assert.strictEqual(cari('leanne').length, 1);
  assert.strictEqual(cari('clementine')[0].email, '[EMAIL-REDACTED]');
  console.log('Pencarian "leanne" -> 1 hasil; "clementine" email [EMAIL-REDACTED]. OK');
  // id tidak ada -> jsonplaceholder kembalikan {} (catat perilaku API)
  const kosong = await (await fetch('https://jsonplaceholder.typicode.com/users/999')).json();
  assert.deepStrictEqual(kosong, {});
  console.log('Detail id=999 -> {} (API tidak 404, kembalikan objek kosong — perlu ditangani di UI).');
  console.log('PASS Ronde 2: routing 3 kasus + pencarian + perilaku id tak ada terverifikasi.');
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
