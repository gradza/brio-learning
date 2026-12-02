// L38 — Autentikasi Session dan JWT (Backend & API)
// Latihan Space: POST /login -> JWT; GET /profil hanya dengan token valid.
// Uji: tanpa token, token salah, token benar.
//
// JWT dibuat dari nol dengan crypto bawaan Node (HMAC-SHA256, base64url):
// header.payload.signature — signature menjamin isi token tidak diubah.
// (Di produksi pakai pustaka jsonwebtoken + bcrypt + secret dari env; di sini
// implementasi manual agar mekanisme JWT-nya terlihat.)
const http = require('node:http');
const crypto = require('node:crypto');

const SECRET = 'rahasia-jangan-disebar';
const PENGGUNA = { email: '[EMAIL-REDACTED]', kataSandi: 'rahasia123', userId: 1 };

function b64url(obj) {
  return Buffer.from(typeof obj === 'string' ? obj : JSON.stringify(obj))
    .toString('base64url');
}
function buatToken(payload) {
  const header = b64url({ alg: 'HS256', typ: 'JWT' });
  const isi = b64url({ ...payload, exp: Math.floor(Date.now() / 1000) + 3600 });
  const tanda = crypto.createHmac('sha256', SECRET).update(`${header}.${isi}`).digest('base64url');
  return `${header}.${isi}.${tanda}`;
}
function verifikasiToken(token) {
  const [header, isi, tanda] = token.split('.');
  if (!header || !isi || !tanda) return null;
  const hitung = crypto.createHmac('sha256', SECRET).update(`${header}.${isi}`).digest('base64url');
  if (tanda !== hitung) return null; // signature tidak cocok -> isi diubah
  const payload = JSON.parse(Buffer.from(isi, 'base64url').toString());
  if (payload.exp < Math.floor(Date.now() / 1000)) return null;
  return payload;
}

function cekLogin(req, res) {
  const token = (req.headers.authorization || '').split(' ')[1];
  if (!token) { res.writeHead(401, { 'Content-Type': 'application/json' }); res.end(JSON.stringify({ pesan: 'Belum login' })); return null; }
  const payload = verifikasiToken(token);
  if (!payload) { res.writeHead(401, { 'Content-Type': 'application/json' }); res.end(JSON.stringify({ pesan: 'Token tidak valid' })); return null; }
  return payload;
}

const server = http.createServer((req, res) => {
  let body = '';
  req.on('data', (c) => { body += c; });
  req.on('end', () => {
    if (req.method === 'POST' && req.url === '/login') {
      const { email, kataSandi } = JSON.parse(body || '{}');
      if (email === PENGGUNA.email && kataSandi === PENGGUNA.kataSandi) {
        const token = buatToken({ userId: PENGGUNA.userId, email });
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ token }));
      } else {
        res.writeHead(401, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ pesan: 'Email atau kata sandi salah' }));
      }
      return;
    }
    if (req.method === 'GET' && req.url === '/profil') {
      const payload = cekLogin(req, res);
      if (!payload) return;
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ userId: payload.userId, email: payload.email, pesan: 'Profil rahasia' }));
      return;
    }
    res.writeHead(404, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ pesan: 'Tidak ditemukan' }));
  });
});

if (require.main === module) {
  server.listen(0, () => console.log(`L38 server jalan di port ${server.address().port}`));
}
module.exports = { server, buatToken, verifikasiToken };
