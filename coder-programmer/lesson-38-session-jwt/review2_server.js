// L38 Review 2 — roles + refresh token + blacklist (JWT dari nol, crypto bawaan Node).
// 2 akun dummy: admin/admin123 (role admin), user/user123 (role user).
// Access token 5 menit, refresh token 1 hari (type 'refresh'). Logout memasukkan
// access token ke blacklist (Set) -> 401. Middleware membedakan 401 (tidak ada
// token / token tidak valid / kadaluarsa / di-blacklist) dari 403 (token valid
// tapi role tidak cukup). Refresh token tidak bisa dipakai sebagai access token.
const http = require('node:http');
const crypto = require('node:crypto');

const RAHASIA = 'rahasia-super-aman-r2';
const blacklist = new Set();
const PENGGUNA = { admin: { sandi: 'admin123', role: 'admin' }, user: { sandi: 'user123', role: 'user' } };

const b64url = (buf) => Buffer.from(buf).toString('base64url');
function buatToken(payload, masaBerlakuDetik) {
  const header = { alg: 'HS256', typ: 'JWT' };
  // jti unik per token: tanpa ini, dua token dengan payload + exp yang sama
  // (dibuat dalam detik yang sama) akan IDENTIK — token baru hasil refresh
  // akan ikut ter-blacklist bersama token lama.
  const isi = { ...payload, jti: crypto.randomUUID(), exp: Math.floor(Date.now() / 1000) + masaBerlakuDetik };
  const bagian = `${b64url(JSON.stringify(header))}.${b64url(JSON.stringify(isi))}`;
  const tanda = crypto.createHmac('sha256', RAHASIA).update(bagian).digest();
  return `${bagian}.${b64url(tanda)}`;
}
function verifikasiToken(token, tipe = 'access') {
  if (!token) return null;
  const [headerB64, isiB64, tanda] = token.split('.');
  if (!headerB64 || !isiB64 || !tanda) return null;
  const bagian = `${headerB64}.${isiB64}`;
  const diharapkan = b64url(crypto.createHmac('sha256', RAHASIA).update(bagian).digest());
  if (tanda !== diharapkan) return null; // payload diubah -> tanda tangan tidak cocok
  const isi = JSON.parse(Buffer.from(isiB64, 'base64url').toString());
  if (isi.exp < Math.floor(Date.now() / 1000)) return null; // kadaluarsa
  if (isi.type !== tipe) return null; // refresh token bukan access token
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
function butuhLogin(req, res) {
  const token = tokenDariReq(req);
  if (!token || blacklist.has(token)) return null;
  return verifikasiToken(token, 'access');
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
      const isi = butuhLogin(req, res);
      if (!isi) return kirim(res, 401, { error: 'Token tidak valid atau kadaluarsa' });
      return kirim(res, 200, { username: isi.username, role: isi.role });
    }
    if (req.method === 'GET' && url.pathname === '/admin') {
      const isi = butuhLogin(req, res);
      if (!isi) return kirim(res, 401, { error: 'Token tidak valid atau kadaluarsa' });
      if (isi.role !== 'admin') return kirim(res, 403, { error: 'Hanya admin yang boleh mengakses' });
      return kirim(res, 200, { pesan: 'Selamat datang di panel admin' });
    }
    if (req.method === 'POST' && url.pathname === '/refresh') {
      const { refreshToken } = await bacaJson(req);
      const isi = verifikasiToken(refreshToken, 'refresh');
      if (!isi) return kirim(res, 401, { error: 'Refresh token tidak valid atau kadaluarsa' });
      return kirim(res, 200, { accessToken: buatToken({ username: isi.username, role: isi.role, type: 'access' }, 300) });
    }
    if (req.method === 'POST' && url.pathname === '/logout') {
      const token = tokenDariReq(req);
      if (!token || !verifikasiToken(token, 'access')) return kirim(res, 401, { error: 'Token tidak valid' });
      blacklist.add(token);
      return kirim(res, 200, { pesan: 'Logout berhasil, token diblacklist' });
    }
    return kirim(res, 404, { error: 'Rute tidak ditemukan' });
  } catch (e) {
    return kirim(res, 400, { error: 'Body JSON tidak valid' });
  }
});

const PORT = 3002;
server.listen(PORT, () => console.log(`L38 Review 2 server jalan di http://localhost:${PORT}`));
