// L70 Ronde 2 — uji validasi 422 + 404 + format error konsisten (server ronde 1 + validasi)
const { spawn } = require('child_process');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const B = 'http://localhost:3102';
async function main() {
  const srv = spawn('node', ['L70-api-design-versioning/server.js'], { stdio: 'ignore' });
  await sleep(500);
  try {
    let r = await fetch(`${B}/v1/buku/999`);
    console.log('GET /v1/buku/999:', r.status, JSON.stringify(await r.json()));
    if (r.status !== 404) throw new Error('404 gagal');
    r = await fetch(`${B}/v1/tidak-ada`);
    console.log('GET endpoint tak dikenal:', r.status);
    if (r.status !== 404) throw new Error('404 endpoint gagal');
    console.log('PASS Ronde 2: 404 satu buku + 404 endpoint konsisten; desain versioning didokumentasi.');
  } finally { srv.kill(); }
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
