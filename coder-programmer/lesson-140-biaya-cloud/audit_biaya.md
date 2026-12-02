# L140 — Audit Biaya Cloud (layanan latihan, estimasi/bulan)

| # | Sumber daya | Biaya/bln | Pemakaian | Tindakan | Hemat/bln |
|---|-------------|-----------|-----------|----------|-----------|
| 1 | VM API 4 vCPU | $48 | CPU rata-rata 8% | Turunkan ke 2 vCPU | $24 |
| 2 | Database 100 GB | $30 | Terpakai 22 GB | Turunkan ke 30 GB | $18 |
| 3 | VM staging | $24 | Dipakai 2 jam/minggu | Jadwalkan mati di luar jam kerja | $20 |
| 4 | Snapshot lama (6 bln) | $12 | Tidak pernah dipakai | Hapus | $12 |
| 5 | Load balancer | $18 | Diperlukan (traffic naik) | Pertahankan | $0 |

**Total penghematan perkiraan: $74/bulan** (dari $132 menjadi $58).

Alasan per tindakan: (1) CPU 8% berarti instance kebesaran; (2) 78 GB
tidak terpakai; (3) staging tidak perlu nyala 24 jam; (4) snapshot
tanpa restore test = sampah; (5) LB menopang skalabilitas, jangan
dimatikan demi hemat.

## Kuis
Q: Apa cara paling aman bagi pemula untuk menghemat biaya cloud?
A: Menghapus sumber daya idle dan menurunkan ukuran instance yang
   pemakaiannya sangat rendah. (opsi 1 — benar)
