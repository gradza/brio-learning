# ADR-001: Session disimpan di store bersama
## Konteks
Dua instance app di belakang load balancer; session di memori lokal hilang
saat request pindah instance dan pengguna ter-logout acak.
## Pilihan
1. Sticky session di load balancer: sederhana, tetapi instance mati = session hilang.
2. Store bersama (Redis/DB): session terbaca semua instance, biaya operasional kecil.
## Keputusan
Pilih pilihan 2: session di store bersama, app stateless.
## Konsekuensi
- Positif: scaling horizontal bebas, deploy tanpa logout massal.
- Negatif: satu dependensi baru yang harus dimonitor dan di-backup.
