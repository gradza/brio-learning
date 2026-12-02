// L69 Ronde 1 — panggil /produk/1 dua kali: pertama DB, kedua cache; tunggu TTL 5 dtk -> DB lagi
const { spawn } = require('child_process');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function get(p) { return (await fetch(`http://localhost:3101${p}`)).json(); }
async function main() {
  const srv = spawn('node', ['L69-redis-caching/server.js'], { stdio: 'ignore' });
  await sleep(500);
  try {
    const r1 = await get('/produk/1');
    const r2 = await get('/produk/1');
    console.log('Panggilan 1:', JSON.stringify(r1));
    console.log('Panggilan 2:', JSON.stringify(r2));
    if (r1.sumber !== 'db' || r2.sumber !== 'cache') throw new Error('sumber tidak sesuai');
    console.log('Menunggu TTL 5 detik kedaluwarsa...');
    await sleep(5200);
    const r3 = await get('/produk/1');
    console.log('Panggilan 3 (setelah TTL):', JSON.stringify(r3));
    if (r3.sumber !== 'db') throw new Error('TTL tidak kedaluwarsa');
    console.log('PASS Ronde 1: panggilan 1=DB, 2=cache, 3(setelah TTL)=DB lagi.');
  } finally { srv.kill(); }
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
