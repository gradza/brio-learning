// L31 Putaran 2 — Refactor Kode Orang Lain (Clean Code)
// ============================================================
// KODE ASLI (tidak diubah, hanya dipakai sebagai pembanding):
// function f(d) { let t = 0; for (let i = 0; i < d.length; i++) {
//   if (d[i].p > 50000) t += d[i].p * 0.9; else t += d[i].p;
//   if (d[i].q > 5) t -= 10000; }
//   if (t > 200000) t += 15000; else t += 25000; return t; }
//
// Arti yang saya baca dari kode asli (sebelum refactor):
// - d = daftar pesanan; tiap pesanan punya p = harga, q = jumlah.
// - Harga di atas Rp50.000 mendapat diskon 10% (dikalikan 0,9).
// - Pesanan dengan jumlah > 5 mendapat potongan Rp10.000.
// - Setelah semua dijumlah, ditambah ongkos kirim: Rp15.000 jika
//   total > Rp200.000, kalau tidak Rp25.000.
// Semua perilaku itu dipertahankan persis — hanya nama, struktur,
// dan angka ajaibnya yang dibersihkan.

"use strict";

// --- Konstanta bernama pengganti angka ajaib ---
const BATAS_HARGA_DISKON = 50000;
const FAKTOR_HARGA_SETELAH_DISKON = 0.9;
const BATAS_JUMLAH_POTONGAN_BANYAK = 5;
const POTONGAN_PEMBELIAN_BANYAK = 10000;
const BATAS_TOTAL_ONGKIR_MURAH = 200000;
const ONGKOS_KIRIM_MURAH = 15000;
const ONGKOS_KIRIM_MAHAL = 25000;

// --- Kode asli, disalin apa adanya untuk pembanding ---
function hitungTotalPesananAsli(daftarPesanan) {
  let t = 0;
  for (let i = 0; i < daftarPesanan.length; i++) {
    if (daftarPesanan[i].p > 50000) t += daftarPesanan[i].p * 0.9;
    else t += daftarPesanan[i].p;
    if (daftarPesanan[i].q > 5) t -= 10000;
  }
  if (t > 200000) t += 15000;
  else t += 25000;
  return t;
}

// --- Versi refactor: fungsi kecil, masing-masing satu tugas ---

function hitungHargaSetelahDiskon(harga) {
  if (harga > BATAS_HARGA_DISKON) {
    return harga * FAKTOR_HARGA_SETELAH_DISKON;
  }
  return harga;
}

function hitungPotonganPembelianBanyak(jumlah) {
  if (jumlah > BATAS_JUMLAH_POTONGAN_BANYAK) {
    return POTONGAN_PEMBELIAN_BANYAK;
  }
  return 0;
}

function hitungTotalSatuPesanan(pesanan) {
  const hargaSetelahDiskon = hitungHargaSetelahDiskon(pesanan.harga);
  const potongan = hitungPotonganPembelianBanyak(pesanan.jumlah);
  return hargaSetelahDiskon - potongan;
}

function hitungTotalSebelumOngkir(daftarPesanan) {
  let total = 0;
  for (const pesanan of daftarPesanan) {
    total += hitungTotalSatuPesanan(pesanan);
  }
  return total;
}

function hitungOngkosKirim(totalSebelumOngkir) {
  if (totalSebelumOngkir > BATAS_TOTAL_ONGKIR_MURAH) {
    return ONGKOS_KIRIM_MURAH;
  }
  return ONGKOS_KIRIM_MAHAL;
}

function hitungTotalPesanan(daftarPesanan) {
  const totalSebelumOngkir = hitungTotalSebelumOngkir(daftarPesanan);
  const ongkosKirim = hitungOngkosKirim(totalSebelumOngkir);
  return totalSebelumOngkir + ongkosKirim;
}

// --- Uji: 3 kasus, asli vs refactor harus sama persis ---
const kasusUji = [
  {
    nama: "Pesanan murah (semua harga di bawah batas diskon)",
    daftarPesanan: [
      { harga: 30000, jumlah: 1 },
      { harga: 20000, jumlah: 2 },
    ],
  },
  {
    nama: "Pesanan mahal (semua harga di atas batas diskon, total > 200rb)",
    daftarPesanan: [
      { harga: 150000, jumlah: 1 },
      { harga: 120000, jumlah: 1 },
    ],
  },
  {
    nama: "Pesanan dalam jumlah banyak (jumlah > 5, potongan berlaku)",
    daftarPesanan: [
      { harga: 60000, jumlah: 10 },
      { harga: 40000, jumlah: 8 },
    ],
  },
];

let semuaLolos = true;
for (const kasus of kasusUji) {
  // Ubah kembali ke bentuk asli {p, q} untuk fungsi pembanding.
  const bentukAsli = kasus.daftarPesanan.map((pesanan) => ({
    p: pesanan.harga,
    q: pesanan.jumlah,
  }));
  const hasilAsli = hitungTotalPesananAsli(bentukAsli);
  const hasilRefactor = hitungTotalPesanan(kasus.daftarPesanan);
  const lolos = hasilAsli === hasilRefactor;
  if (!lolos) semuaLolos = false;
  console.log(
    `[${lolos ? "LOLOS" : "GAGAL"}] ${kasus.nama}: asli=${hasilAsli} refactor=${hasilRefactor}`
  );
}
console.log(
  semuaLolos
    ? "3/3 kasus uji lolos — refactor tidak mengubah hasil."
    : "ADA KASUS GAGAL — refactor mengubah hasil, periksa lagi."
);

// --- Baca ulang sebagai orang asing ---
// Nama yang saya perbaiki saat baca ulang:
// - "hitungTotalSatuPesanan" sempat saya tulis "hitungItem" — terlalu
//   samar, karena tidak jelas item apa dan total apa yang dihitung.
// - "ONGKOS_KIRIM_MAHAL" sempat saya tulis "ONGKOS_KIRIM_BIASA" —
//   "biasa" tidak menjelaskan kapan tarif itu dipakai, sedangkan
//   "mahal" berpasangan jelas dengan "murah" di cabang if/else.
// - Tidak ada lagi nama satu huruf (f, d, t, p, q) di versi refactor;
//   tiap nama bisa dibaca tanpa komentar penjelas.
