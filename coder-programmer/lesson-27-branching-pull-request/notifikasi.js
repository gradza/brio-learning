// notifikasi.js — L27 Putaran 3: logika halaman notifikasi (branch fitur/notifikasi-v2)
// Dipakai oleh notifikasi.html. Fungsi-fungsi di sini dipanggil dari halaman;
// validasi sederhana ditambahkan di commit kedua (Putaran 3).
"use strict";

// Daftar notifikasi yang ditampilkan di halaman.
const daftarNotifikasi = [
  { id: 1, judul: "Selamat datang!", isi: "Akunmu berhasil dibuat.", baru: true },
  { id: 2, judul: "Pelajaran baru", isi: "L27 tentang branching dan pull request sudah tersedia.", baru: false },
];

// Menandai satu notifikasi sebagai sudah dibaca (mengubah flag `baru`).
function tandaiDibaca(id) {
  const notif = daftarNotifikasi.find((n) => n.id === id);
  if (!notif) return false;
  notif.baru = false;
  return true;
}

// Menandai SEMUA notifikasi sebagai sudah dibaca (permintaan reviewer:
// logika ini sebelumnya tertulis inline di atribut onclick halaman, kini
// dipindah ke fungsi bernama agar mudah diuji dan dipakai ulang).
function tandaiSemuaDibaca() {
  daftarNotifikasi.forEach((n) => tandaiDibaca(n.id));
  return hitungNotifikasiBaru();
}

// Menghitung berapa notifikasi yang masih baru (belum dibaca).
function hitungNotifikasiBaru() {
  return daftarNotifikasi.filter((n) => n.baru).length;
}

// Validasi sederhana: sebuah notifikasi sah hanya bila judul dan isi
// tidak kosong (spasi saja tidak dihitung). Dipakai sebelum notifikasi baru
// ditambahkan ke daftar, agar data kosong tidak tampil di halaman.
function validasiNotifikasi(notif) {
  if (!notif || typeof notif.judul !== "string" || typeof notif.isi !== "string") return false;
  return notif.judul.trim().length > 0 && notif.isi.trim().length > 0;
}

if (typeof module !== "undefined") {
  module.exports = { daftarNotifikasi, tandaiDibaca, tandaiSemuaDibaca, hitungNotifikasiBaru, validasiNotifikasi };
}
