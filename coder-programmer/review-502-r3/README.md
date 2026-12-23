# Review 502 ronde 3 — Load balancing & session store

Jalankan: `python3 main.py` (stdlib saja).

Tiga instance (A, B, C) di belakang load balancer round-robin dengan
health check (instance mati tidak menerima request; sehat lagi menerima).

- Mode lama `sessionLokal`: login di A, 6 request bergantian B/C/A —
  4 gagal karena session hanya dikenal A.
- Mode bersama `sharedSessionStore`: 6 request semua OK walau A dimatikan
  di tengah jalan; trafik pindah ke B/C.

Output memuat log tujuan tiap request, perbandingan gagal lokal vs
bersama, dan kesimpulan scale out/pemulihan.
