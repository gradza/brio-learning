# Review 134 ronde 2 — Skalabilitas & load balancing
Merata 300/300/300 membuat C (200) overload 150%. Weighted 2:2:1 -> 360/360/180 (90% semua). A mati: sisa 600, kurang 300 rps -> scale out + rate-limit non-kritis, checkout prioritas; scale out > scale up C (SPOF, batas mesin). Session di Redis, bukan memori lokal.
Kuis: API CPU 30% DB 95% = bottleneck pindah ke database; optimasi query/indeks, cache, skala DB.
