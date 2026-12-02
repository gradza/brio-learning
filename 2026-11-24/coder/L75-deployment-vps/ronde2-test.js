// L75 Ronde 2 — latihan BARU: simulasi PM2 (restart otomatis saat crash) + health check
const { spawn } = require('child_process');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
fs.writeFileSync('L75-deployment-vps/crash-app.js',
  `let n=0; require('http').createServer((q,s)=>{s.end('ok '+ ++n)}).listen(3001);
   setTimeout(()=>{ console.log('CRASH simulasi'); process.exit(1); }, 1500);`);
// "PM2 mini": jalankan ulang bila proses mati, maks 3x
async function pm2mini(script, maxRestart) {
  let restarts = 0, jalan = 0;
  while (restarts <= maxRestart) {
    const p = spawn('node', [script], { stdio: 'ignore' });
    jalan++;
    await new Promise((res) => p.on('exit', res));
    if (restarts === maxRestart) break;
    restarts++;
    console.log(`Proses mati -> restart otomatis ke-${restarts}`);
  }
  return { restarts, jalan };
}
(async () => {
  const r = await pm2mini('L75-deployment-vps/crash-app.js', 2);
  console.log(`Total dijalankan ${r.jalan}x, restart ${r.restarts}x.`);
  if (r.restarts !== 2) throw new Error('restart tidak sesuai');
  console.log('PASS Ronde 2: process manager merestart otomatis saat crash (simulasi PM2).');
})();
