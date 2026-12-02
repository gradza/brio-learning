// L48 Review 3 — "Database" pengguna (file JSON) + alur pendaftaran.
// Mailer disuntikkan (dependency injection) agar bisa dipalsukan di test:
// - mailer sukses: mencatat email yang "terkirim".
// - mailer gagal: melempar Error('SMTP tidak tersedia').
// Keputusan desain: pengguna DISIMPAN dulu, lalu email dikirim; bila email gagal,
// pendaftaran mengembalikan error 'email konfirmasi gagal terkirim' tetapi
// pengguna tetap terdaftar (bisa kirim ulang) — perilaku ini didokumentasikan
// dan diuji di integration test.
const fs = require('node:fs');
const { validasiEmail, validasiPassword } = require('./review3_validasi.js');

function bacaPengguna(dbPath) {
  if (!fs.existsSync(dbPath)) return [];
  return JSON.parse(fs.readFileSync(dbPath, 'utf8'));
}
function simpanPengguna(dbPath, daftar) {
  fs.writeFileSync(dbPath, JSON.stringify(daftar, null, 2));
}
function daftarPengguna(email, password, { dbPath, mailer }) {
  if (!validasiEmail(email)) throw new Error('Email tidak valid');
  if (!validasiPassword(password)) throw new Error('Password minimal 8 karakter');
  const daftar = bacaPengguna(dbPath);
  if (daftar.some((u) => u.email === email)) {
    throw new Error('Email sudah terdaftar');
  }
  const penggunaBaru = { email, password: '***tersimpan-ter-hash***', terdaftar: new Date().toISOString() };
  try {
    simpanPengguna(dbPath, [...daftar, penggunaBaru]);
  } catch (e) {
    throw new Error(`Gagal menyimpan ke database: ${e.message}`);
  }
  try {
    mailer.kirim(email, 'Konfirmasi pendaftaran');
  } catch (e) {
    throw new Error(`Email konfirmasi gagal terkirim: ${e.message}`);
  }
  return { email, pesan: 'Pendaftaran berhasil, cek email konfirmasi' };
}
module.exports = { daftarPengguna, bacaPengguna };
