// L75 Ronde 1 — jalankan app.js, curl, dan validasi struktur nginx.conf + ecosystem.config.js
const { spawn } = require('child_process');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function main() {
  const app = spawn('node', ['L75-deployment-vps/app.js'], { stdio: 'ignore', env: { ...process.env, PORT: '3000' } });
  await sleep(600);
  try {
    const r = await fetch('http://localhost:3000/');
    const teks = await r.text();
    console.log('GET / ->', r.status, JSON.stringify(teks));
    if (r.status !== 200 || !teks.includes('Hello World')) throw new Error('app tidak merespons');
    const nginx = fs.readFileSync('L75-deployment-vps/nginx.conf', 'utf8');
    for (const wajib of ['listen 80;', 'proxy_pass http://127.0.0.1:3000;', 'server_name']) {
      if (!nginx.includes(wajib)) throw new Error('nginx.conf kehilangan: ' + wajib);
    }
    console.log('nginx.conf: listen 80 + proxy_pass ke 127.0.0.1:3000 + server_name OK (validasi struktur).');
    const eco = require('./ecosystem.config.js');
    if (!eco.apps[0].autorestart || eco.apps[0].env.PORT !== 3000) throw new Error('ecosystem.config.js salah');
    console.log('ecosystem.config.js (PM2): autorestart=true, PORT=3000 OK.');
    console.log('PASS Ronde 1: app Hello World jalan + Nginx config + PM2 config terverifikasi.');
  } finally { app.kill(); }
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
