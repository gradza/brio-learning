// L70 Ronde 1 — uji 3 skenario via HTTP nyata
const { spawn } = require('child_process');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const B = 'http://localhost:3102';
async function main() {
  const srv = spawn('node', ['L70-api-design-versioning/server.js'], { stdio: 'ignore' });
  await sleep(500);
  try {
    // Skenario 1: pinjam buku 5 (tersedia) -> 201
    let r = await fetch(`${B}/v1/peminjaman`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ buku_id: 5, anggota_id: 3 }) });
    console.log('Skenario 1 pinjam buku 5:', r.status, JSON.stringify(await r.json()));
    if (r.status !== 201) throw new Error('skenario 1 gagal');
    // Skenario 2: pinjam lagi buku 5 -> 409
    r = await fetch(`${B}/v1/peminjaman`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ buku_id: 5, anggota_id: 4 }) });
    console.log('Skenario 2 pinjam ulang buku 5:', r.status, JSON.stringify(await r.json()));
    if (r.status !== 409) throw new Error('skenario 2 gagal');
    // Skenario 3: pagination page=2&limit=2
    r = await fetch(`${B}/v1/buku?page=2&limit=2`);
    const d = await r.json();
    console.log('Skenario 3 pagination:', JSON.stringify(d));
    if (r.status !== 200 || d.page !== 2 || d.data.length !== 2 || d.total_pages !== 3) throw new Error('skenario 3 gagal');
    // GET satu buku id 5 (kuis Space)
    r = await fetch(`${B}/v1/buku/5`);
    const b5 = await r.json();
    console.log('GET /v1/buku/5:', r.status, JSON.stringify(b5));
    if (b5.id !== 5 || b5.tersedia !== false) throw new Error('kuis endpoint gagal');
    console.log('PASS Ronde 1: 3 skenario + GET /v1/buku/5 benar.');
  } finally { srv.kill(); }
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
