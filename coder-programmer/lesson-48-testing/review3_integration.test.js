// L48 Review 3 — 1 integration test pendaftaran (tanpa browser).
// Membuktikan: email baru tersimpan di database; email yang sama tidak bisa
// didaftarkan dua kali; kegagalan simpan DB dilaporkan; kegagalan kirim email
// dilaporkan (pengguna tetap tersimpan — bisa kirim ulang).
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { daftarPengguna, bacaPengguna } = require('./review3_db.js');

const dirTmp = fs.mkdtempSync(path.join(os.tmpdir(), 'daftar-r3-'));
const dbPath = path.join(dirTmp, 'pengguna.json');
const mailerSukses = { terkirim: [], kirim(email, subjek) { this.terkirim.push({ email, subjek }); } };
const mailerGagal = { kirim() { throw new Error('SMTP tidak tersedia'); } };

// 1) Email baru tersimpan di database
const hasil = daftarPengguna('[EMAIL-REDACTED]', 'kata-sandi-aman', { dbPath, mailer: mailerSukses });
assert.strictEqual(hasil.pesan, 'Pendaftaran berhasil, cek email konfirmasi');
assert.strictEqual(bacaPengguna(dbPath).length, 1);
assert.strictEqual(bacaPengguna(dbPath)[0].email, '[EMAIL-REDACTED]');
assert.strictEqual(mailerSukses.terkirim.length, 1);
console.log('Integration 1 OK: email baru tersimpan di DB + email konfirmasi terkirim');

// 2) Email yang sama tidak bisa didaftarkan dua kali
assert.throws(
  () => daftarPengguna('[EMAIL-REDACTED]', 'kata-sandi-lain', { dbPath, mailer: mailerSukses }),
  /Email sudah terdaftar/
);
assert.strictEqual(bacaPengguna(dbPath).length, 1, 'tidak boleh ada duplikat');
console.log('Integration 2 OK: email sama ditolak, DB tetap 1 pengguna');

// 3) Data gagal tersimpan di database (folder induk dbPath tidak ada -> tulis gagal)
assert.throws(
  () => daftarPengguna('[EMAIL-REDACTED]', 'kata-sandi-aman', { dbPath: path.join(dirTmp, 'tidak-ada', 'pengguna.json'), mailer: mailerSukses }),
  /Gagal menyimpan ke database/
);
console.log('Integration 3 OK: kegagalan simpan DB dilaporkan sebagai error');

// 4) Email konfirmasi tidak terkirim
assert.throws(
  () => daftarPengguna('[EMAIL-REDACTED]', 'kata-sandi-aman', { dbPath, mailer: mailerGagal }),
  /Email konfirmasi gagal terkirim/
);
assert.ok(bacaPengguna(dbPath).some((u) => u.email === '[EMAIL-REDACTED]'),
  'pengguna tetap tersimpan meski email gagal (bisa kirim ulang)');
console.log('Integration 4 OK: kegagalan kirim email dilaporkan; pengguna tetap tersimpan');

fs.rmSync(dirTmp, { recursive: true, force: true });
console.log('L48 Review 3 — integration test: 4/4 LOLOS');
