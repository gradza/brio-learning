# 508 inventaris cloud (fiktif)

| Sumber daya | $/bln | Pakai % | Pemilik | Lingkungan |
|---|---:|---:|---|---|
| api-prod-1 | 240 | 45 | backend | prod |
| api-prod-2 | 240 | 40 | backend | prod |
| worker-batch | 200 | 8 | data | prod |
| db-prod | 320 | 65 | backend | prod |
| snapshot-lama | 64 | 0 | platform | prod |
| staging-1 | 120 | 5 | qa | staging |
| cache-prod | 90 | 55 | backend | prod |
| log-archive | 45 | 20 | platform | prod |

Total $1319/bln. Tagging per pemilik+lingkungan + budget alert dulu.

- Hemat $183.33/bln: worker-batch hanya 02.00-04.00: jadwalkan mati di luar jam itu. Risiko: batch telat bila jadwal berubah; beri buffer + alert.
- Hemat $48.00/bln: snapshot-lama retensi lewat: arsipkan/hapus sesuai kebijakan 90 hari. Risiko: kehilangan titik pemulihan lama; pastikan backup terverifikasi.
- Hemat $72.00/bln: staging-1 pemakaian 5%: matikan malam/weekend. Risiko: QA pagi hari menunggu startup; otomatiskan nyala terjadwal.
