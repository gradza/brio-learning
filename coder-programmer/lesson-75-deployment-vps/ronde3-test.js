// L75 Ronde 3 — verifikasi checklist: .env TIDAK bocor ke repo + port health check
const fs = require('fs');
const assert = require('assert');
// Simulasi: pastikan tidak ada file .env berisi secret di folder deploy
const files = fs.readdirSync('L75-deployment-vps');
assert.ok(!files.includes('.env'), 'file .env tidak boleh ikut ter-commit di folder deploy');
console.log('File di folder deploy:', files.join(', '));
console.log('Tidak ada .env di folder deploy — secret tidak bocor. OK');
// Health check endpoint app.js (jalankan sebentar)
const { spawn } = require('child_process');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const app = spawn('node', ['L75-deployment-vps/app.js'], { stdio: 'ignore', env: { ...process.env, PORT: '3000' } });
  await sleep(500);
  try {
    const r = await fetch('http://localhost:3000/');
    assert.strictEqual(r.status, 200);
    console.log('Health check GET / -> 200 OK.');
    console.log('PASS Ronde 3: checklist deploy + health check terverifikasi.');
  } finally { app.kill(); }
})();
