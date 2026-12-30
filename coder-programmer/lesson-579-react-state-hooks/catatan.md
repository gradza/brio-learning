# 579 — React State dan Hooks: useState serta useEffect yang Tepat
Track: Web Frontend | 26 Des 2026

## Konsep (kata sendiri)
Props diterima dari induk; state dimiliki komponen dan diubah lewat setter yang memicu render ulang (mengubah variabel biasa tidak). Nilai baru bergantung nilai lama -> bentuk fungsi setJumlah(s=>s+1) agar updater berurutan memakai nilai terbaru, bukan snapshot basi. Array/objek state tidak dimutasi: buat salinan baru (map/spread) supaya React sadar ada perubahan. Nilai turunan (jumlah belum selesai) dihitung saat render, bukan state tambahan. useEffect menjalankan efek samping; array dependensi menentukan kapan ia jalan lagi — deps salah = efek basi atau loop.

## Latihan & uji
main.py memodelkan antrean updater useState (3x functional = 3, 2x nilai basi = 1, membuktikan bug-nya), daftar tugas immutable (tambah + tandai selesai membuat array baru, array lama utuh), hitungan turunan, dan Effect ber-deps (jalan 3 dari 4 render). Semua assert lulus.

## Kuis
Q: Mengapa setJumlah(s => s + 1) lebih aman daripada setJumlah(jumlah + 1)?
A: Karena selalu memakai nilai state terbaru. Alasan: updater menerima nilai hasil antrean sebelumnya, bukan variabel snapshot render lama.

## Refleksi
Membuktikan versi basi kehilangan increment membuat aturan functional-update tidak lagi sekadar hafalan.

## Catatan jujur
SIMULASI: tidak ada runtime React/browser di latihan ini; main.py memodelkan semantik useState/useEffect di Python stdlib. Komponen JSX asli belum dijalankan. Lokal, tanpa commit GitHub.
