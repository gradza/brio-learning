
"""485 r3: matriks 1-5 empat layanan usulan reservasi klinik."""
import pathlib
HERE=pathlib.Path(__file__).parent
# skor 1-5; konsistensi tinggi = makin TIDAK layak dipisah dari pasangannya
matriks={
 "Jadwal":      {"skala":2,"ubah":3,"isolasi":3,"kepemilikan":2,"konsistensi":5},
 "Rekam Medis": {"skala":1,"ubah":2,"isolasi":4,"kepemilikan":2,"konsistensi":4},
 "Penagihan":   {"skala":1,"ubah":2,"isolasi":3,"kepemilikan":2,"konsistensi":5},
 "Pengingat":   {"skala":5,"ubah":3,"isolasi":5,"kepemilikan":3,"konsistensi":1},
}
for m,s in matriks.items(): print(m,s)
# Skor ekstraksi kasar: skala+isolasi-konsistensi
skor={m:s["skala"]+s["isolasi"]-s["konsistensi"] for m,s in matriks.items()}
print("skor ekstraksi:",skor)
assert max(skor,key=skor.get)=="Pengingat" and skor["Pengingat"]==9
dok="""# Audit 485 r3 — Usulan 4 Layanan Reservasi Klinik

Data: 5 pengembang, deploy 2x/minggu tanpa konflik berarti, trafik stabil
kecuali Pengingat melonjak 10x selama 15 menit tiap pagi, Rekam Medis butuh
audit akses ketat, Jadwal+Penagihan harus selalu konsisten.

Matriks skor 1-5 (skala mandiri / frekuensi ubah / isolasi gagal /
kepemilikan tim / kebutuhan konsistensi):

| Modul | Skala | Ubah | Isolasi | Kepemilikan | Konsistensi |
|---|---:|---:|---:|---:|---:|
| Jadwal | 2 | 3 | 3 | 2 | 5 |
| Rekam Medis | 1 | 2 | 4 | 2 | 4 |
| Penagihan | 1 | 2 | 3 | 2 | 5 |
| Pengingat | 5 | 3 | 5 | 3 | 1 |

Alur sebelum: satu proses, transaksi lokal Jadwal+Penagihan, Pengingat
dipanggil in-process. Alur sesudah bila dipecah semua: gateway->Jadwal,
Jadwal->Rekam Medis, gateway->Penagihan, Penagihan->Jadwal (konfirmasi),
Penagihan->Pengingat, Jadwal->Pengingat = 6 panggilan jaringan sinkron.
Risiko: latency berlipat tiap hop, kegagalan sebagian (jadwal dibuat,
penagihan gagal -> pasien tertagih/jadwal yatim), duplikasi data pasien di
Jadwal/Rekam/Penagihan yang harus disinkronkan, audit akses Rekam Medis
menyebar ke tiap pemanggil.

Keputusan: ekstrak HANYA Pengingat lebih dulu, ASINKRON via outbox+antrean
(lonjakan 15 menit diserap antrean, kegagalannya tidak menggagalkan
reservasi, konsistensi skor 1). Jadwal, Rekam Medis, Penagihan tetap modular
monolith: tim 5 orang, deploy tanpa konflik, konsistensi 4-5.

Ekstraksi bertahap tanpa henti: (1) tulis event pengingat ke outbox dalam
transaksi yang sama; (2) worker membaca outbox, kirim ganda dicegah
idempotency key; (3) bandingkan kiriman lama vs worker 2 minggu (shadow);
(4) alihkan penuh, jalur lama jadi fallback 1 rilis.

Metrik lanjut/rollback: (1) p95 keterlambatan pengingat < 5 menit dan
kegagalan kirim < 0,5% selama 4 minggu -> lanjut; bila dilanggar 7 hari
berturut -> rollback ke in-process. (2) Error rate reservasi tidak naik
> 0,1 poin persen dan p95 reservasi tidak naik > 10% -> bila dilanggar,
hentikan pemisahan berikutnya dan tinjau ulang batas modul.
"""
(HERE/"audit-keputusan.md").write_text(dok)
print("keputusan: ekstrak Pengingat asinkron saja; sisanya modular monolith")
print("485 r3 OK")
