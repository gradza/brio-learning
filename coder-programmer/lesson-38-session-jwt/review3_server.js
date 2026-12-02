// L38 Review 3 — roles + refresh + logout MEREVOKASI refresh token.
// Perbedaan dari ronde 2: logout kini membatalkan REFRESH token (bukan hanya
// access token). Refresh token yang sudah di-logout tidak bisa dipakai lagi
// untuk meminta access token baru. Access token tetap 5 menit, refresh 1 hari.
const http = require('node:http');
const crypto = require('node:crypto');

const RAHASIA = 'rahasia-super-aman-r3';
const blacklistAccess = new Set();
const blacklistRefresh = new Set();
const PENGGUNA = { admin: { sandi: 'admin123', role: 'admin' }, user: { sandi: 'user123', role: 'user' } };

const b64url = (buf) => Buffer.from(buf).toString('base64url');
function buatToken(payload, masaBerlakuDetik) {
  const header = { alg: 'HS256', typ: 'JWT' };
  const isi = { ...payload, jti: crypto.randomUUID(), exp: Math.floor(Date.now() / 1000) + masaBerlakuDetik };
  const bagian = `${b64url(JSON.stringify(header))}.${b64url(JSON.stringify(isi))}`;
  const tanda = crypto.createHmac('sha256', RAHASIA).update(bagian).digest();
  return `${bagian}.${b64url(tanda)}`;
}
function verifikasiToken(token, tipe) {
  if (!token) return null;
  const [headerB64, isiB64, tanda] = token.split('.');
  if (!headerB64 || !isiB64 || !tanda) return null;
  const bagian = `${headerB64}.${isiB64}`;
  const diharapkan = b64url(crypto.createHmac('sha256', RAHASIA).update(bagian).digest());
  if (tanda !== diharapkan) return null;
  const isi = JSON.parse(Buffer.from(isiB64, 'base64url').toString());
  if (isi.exp < Math.floor(Date.now() / 1000)) return null;
  if (isi.type !== tipe) return null;
  return isi;
}
function kirim(res, status, objek) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(objek));
}
async function bacaJson(req) {
  let data = '';
  for await (const potong of req) data += potong;
  return data ? JSON.parse(data) : {};
}
function tokenDariReq(req) {
  const h = req.headers.authorization || '';
  return h.startsWith('Bearer ') ? h.slice(7) : null;
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  try {
    if (req.method === 'POST' && url.pathname === '/login') {
      const { username, password } = await bacaJson(req);
      const akun = PENGGUNA[username];
      if (!akun || akun.sandi !== password) return kirim(res, 401, { error: 'Username atau password salah' });
      return kirim(res, 200, {
        accessToken: buatToken({ username, role: akun.role, type: 'access' }, 300),
        refreshToken: buatToken({ username, role: akun.role, type: 'refresh' }, 86400),
      });
    }
    if (req.method === 'GET' && url.pathname === '/profil') {
      const token = tokenDariReq(req);
      const isi = token && !blacklistAccess.has(token) ? verifikasiToken(token, 'access') : null;
      if (!isi) return kirim(res, 401, { error: 'Token tidak valid atau kadaluarsa' });
      return kirim(res, 200, { username: isi.username, role: isi.role });
    }
    if (req.method === 'GET' && url.pathname === '/admin') {
      const token = tokenDariReq(req);
      const isi = token && !blacklistAccess.has(token) ? verifikasiToken(token, 'access') : null;
      if (!isi) return kirim(res, 401, { error: 'Token tidak valid atau kadaluarsa' });
      if (isi.role !== 'admin') return kirim(res, 403, { error: 'Hanya admin yang boleh mengakses' });
      return kirim(res, 200, { pesan: 'Selamat datang di panel admin' });
    }
    if (req.method === 'POST' && url.pathname === '/refresh') {
      const { refreshToken } = await bacaJson(req);
      if (!refreshToken || blacklistRefresh.has(refreshToken)) {
        return kirim(res, 401, { error: 'Refresh token sudah dibatalkan' });
      }
      const isi = verifikasiToken(refreshToken, 'refresh');
      if (!isi) return kirim(res, 401, { error: 'Refresh token tidak valid atau kadaluarsa' });
      return kirim(res, 200, { accessToken: buatToken({ username: isi.username, role: isi.role, type: 'access' }, 300) });
    }
    if (req.method === 'POST' && url.pathname === '/logout') {
      const { refreshToken } = await bacaJson(req);
      const token = tokenDariReq(req);
      if (token) blacklistAccess.add(token);
      if (refreshToken) blacklistRefresh.add(refreshToken);
      return kirim(res, 200, { pesan: 'Logout berhasil, access + refresh token dibatalkan' });
    }
    return kirim(res, 404, { error: 'Rute tidak ditemukan' });
  } catch (e) {
    return kirim(res, 400, { error: 'Body JSON tidak valid' });
  }
});

const PORT = 3004;
server.listen(PORT, () => console.log(`L38 Review 3 server jalan di http://localhost:${PORT}`));
