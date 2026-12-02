# BS50 — Scoring Target: Scorecard 3 Program Bug Bounty Publik

Penilaian pasif dari halaman program publik (tanpa pemindaian/pengujian
aktif). Catatan jujur: angka payout dan status audit di bawah adalah
gambaran dari profil publik program-program ini per pengetahuan umum;
bukan hasil fetch langsung di sesi ini (egress dibatasi) — sebelum
memilih target final, verifikasi ulang di halaman program resmi.

| Kriteria | A. Immunefi — program DeFi besar (mis. Wormhole) | B. HackerOne — program SaaS besar (mis. Shopify) | C. Immunefi — program DeFi menengah (TVL <$100jt) |
|---|---|---|---|
| TVL / skala aset | Sangat tinggi (miliar $) | N/A (bukan Web3; basis pengguna besar) | Menengah |
| Riwayat audit | Banyak audit top-tier, tapi permukaan besar | Audit berkala, scope web/API luas | 1-2 audit |
| Payout maks | Sampai jutaan $ (critical) | Sampai puluhan ribu $ | Sampai ratusan ribu $ |
| Respons / triage | Cepat (SLA jam-hari) | Cepat, tim triage besar | Bervariasi |
| Scope | Luas tapi banyak aset sudah diaudit | Luas, banyak subdomain | Sempit-menengah |

## Pilihan prioritas: C (program DeFi menengah)
Alasan: TVL tinggi saja tidak cukup — program A punya TVL tertinggi
tapi sudah diaudit berkali-kali oleh firma top dan scope-nya padat
saingan; peluang menemukan bug kritis baru lebih kecil dan waktu
triage bersaing dengan banyak hunter. Program C punya TVL cukup
untuk payout yang bermakna, audit lebih sedikit (permukaan yang belum
disisir lebih luas), dan scope yang masih bisa dipelajari tuntas
dalam waktu wajar. Program B jadi cadangan kedua karena scope web
yang luas dan triage cepat, cocok bila target Web3 sedang sepi.

## Kuis
Q: Mengapa skor TVL tinggi saja tidak cukup untuk memilih target Web3?
A: Karena program dengan TVL tinggi bisa memiliki scope sempit, audit
   baru yang bersih, payout rendah, atau respons triage lambat.
   (opsi 3 — benar)
