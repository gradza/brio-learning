# Risiko & Mitigasi — Klasifikasi Maksud Layanan Pelanggan

Angka akurasi per irisan ada di `main.py` (dihitung dari data contoh):
keseluruhan 89,4%, tetapi dialek daerah 60% dan informal/slang 65%.

## Risiko privasi
- Pesan pelanggan memuat nama, nomor telepon, dan kadang nomor rekening;
  log evaluasi yang menyimpan teks mentah memperluas permukaan kebocoran.
- **Mitigasi:** redaksi PII sebelum masuk set evaluasi/log, retensi log
  mentah ≤ 30 hari, akses berbasis peran, dan jangan latih ulang dari log
  tanpa persetujuan + anonimisasi.

## Skenario penyalahgunaan
- Pengguna jahat membanjiri kanal dengan pesan dialek/informal yang sengaja
  salah klasifikasi agar keluhan penipuan ter-routing ke antrean lambat,
  memberi waktu menarik dana.
- **Mitigasi:** kata kunci risiko tinggi (penipuan, rekening dibobol) selalu
  eskalasi ke manusia apa pun hasil model; pantau akurasi per irisan
  mingguan; ambang keyakinan rendah -> antrean manusia, bukan tebakan.

## Keadilan irisan
- Merilis berdasar rata-rata 89,4% berarti layanan sistematis lebih buruk
  untuk penutur dialek daerah. Gerbang rilis: **tiap irisan ≥ 85%**, bukan
  rata-rata; laporkan tabel irisan di setiap catatan rilis.
