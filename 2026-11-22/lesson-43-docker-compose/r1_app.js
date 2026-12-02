// L43 — aplikasi Node dari service "app" di docker-compose.yml.
// Membaca DATABASE_URL dan REDIS_URL dari environment (seperti yang diteruskan
// Compose), memakai sqlite file sebagai pengganti Postgres agar koneksi database
// benar-benar terjadi di simulasi lokal ini.
const http = require('node:http');
const { execFileSync } = require('node:child_process');
const path = require('node:path');

const DB = path.join(__dirname, 'r1_app.db');
const port = process.env.PORT || 3000;

// "Migrasi" sederhana: pastikan tabel ada (peran service db).
execFileSync('sqlite3', [DB, 'CREATE TABLE IF NOT EXISTS kunjungan (id INTEGER PRIMARY KEY AUTOINCREMENT, waktu TEXT);']);

const server = http.createServer((req, res) => {
  if (req.url === '/') {
    execFileSync('sqlite3', [DB, `INSERT INTO kunjungan (waktu) VALUES ('${new Date().toISOString()}');`]);
    const jumlah = execFileSync('sqlite3', [DB, 'SELECT COUNT(*) FROM kunjungan;']).toString().trim();
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({
      pesan: 'Halo dari service app',
      database_url: process.env.DATABASE_URL || '(tidak diset)',
      redis_url: process.env.REDIS_URL || '(tidak diset)',
      kunjungan_ke_db: Number(jumlah),
    }));
    return;
  }
  res.writeHead(404); res.end();
});
server.listen(port, () => console.log(`app jalan di port ${port} (DATABASE_URL=${process.env.DATABASE_URL})`));
