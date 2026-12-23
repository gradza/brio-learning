# 140 R3 — Hemat 35% berpagar
Jadwal nonproduksi Sen-Jum 09.00-17.00 Asia/Jakarta, pengecualian lembur via tag
keep-until bertanggal. Snapshot: verifikasi pemilik+kebutuhan pemulihan, tag, karantina
14 hari, baru hapus — penghematan snapshot hanya dihitung setelah verifikasi itu.
Peringatan anggaran 50/80/100%. Pantau 48 jam: CPU, latensi, akses staging; rollback bila
CPU>85% berkelanjutan / latensi naik >20% / staging tak terakses saat jam kerja.
Risiko terbesar: snapshot ternyata dibutuhkan / db_test right-size terlalu kecil; dicegah
karantina+verifikasi dan pemantauan dengan rollback siap.
Kuis: CPU rata-rata 18% tapi puncak 88% -> pertahankan kapasitas puncak/autoscaling,
hemat dari sumber daya idle+nonproduksi.
