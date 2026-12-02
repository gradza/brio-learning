# L138 — Arsitektur Mobile Offline-First

Prinsip: data lokal adalah sumber kebenaran; sync hanya antrean.
Simulasi `simulasi_sync.py` (cermin `notes_app.dart`): Wi-Fi mati ->
3 catatan berlabel "Menunggu sync" dan tetap muncul di daftar ->
Wi-Fi nyala -> ketiganya berubah "Tersinkron", antrean kosong.

Catatan jujur: aplikasi Flutter aslinya tidak dijalankan di emulator
di mesin ini; yang dieksekusi adalah simulasi logika yang sama.

## Kuis
Q: Apa prinsip utama arsitektur offline-first?
A: Data lokal adalah sumber kebenaran utama dan disinkronkan saat
   online. (opsi 1 — benar)
