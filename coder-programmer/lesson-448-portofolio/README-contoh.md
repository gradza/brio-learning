# CSV Fix & Export

**Masalah:** file CSV dari spreadsheet lokal sering rusak (pemisah titik koma,
encoding campur) saat dibuka alat lain. Ekstensi ini memperbaikinya 100% lokal.

**Demo:** tangkapan layar di `docs/demo.png`; coba langsung lewat
"Load unpacked" (instruksi di bawah) — tanpa server, tanpa akun.

**Cara menjalankan:**
1. Clone repo ini.
2. Buka `chrome://extensions`, aktifkan Developer mode.
3. "Load unpacked" -> pilih folder repo. Klik ikon ekstensi.

**Keputusan teknis:** Manifest V3 popup-only, 0 permission, pemrosesan lokal
(privasi), UI dua bahasa (EN/ID). Alternatif server ditolak: data pengguna
tidak perlu meninggalkan perangkat.

**Bukti pengujian:** `python3 -m pytest` / perintah test repo — parser diuji
kasus pemisah `;`, kutip ganda, dan baris kosong.
