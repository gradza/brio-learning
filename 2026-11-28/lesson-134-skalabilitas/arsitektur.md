# L134 — Skalabilitas dan Load Balancing

```
                +------------------+
                |  Load Balancer   |
                |  (health check)  |
                +--------+---------+
                         |
            +------------+------------+
            |                         |
     +--------------+          +--------------+
     |  API Server 1|          |  API Server 2|
     |  (stateless) |          |  (stateless) |
     +------+-------+          +------+-------+
            |                         |
            +------------+------------+
                         |
              +----------+----------+
              |  Redis (session/   |
              |  cache bersama)    |
              +----------+----------+
                         |
              +----------+----------+
              |  Database (1 node,  |
              |  + replika baca)    |
              +---------------------+
```

## 5 kalimat penjelasan
1. Session tidak boleh disimpan di memori lokal server karena request
   berikutnya bisa mendarat di server lain dan session itu hilang.
2. Session disimpan di Redis bersama agar server mana pun bisa melayani
   request apa pun tanpa kehilangan status login pengguna.
3. Jika satu server API mati, load balancer mendeteksinya lewat health
   check dan mengalihkan semua traffic ke server yang masih hidup.
4. Pengguna tidak merasakan apa-apa selain mungkin satu request gagal
   lalu berhasil saat dicoba ulang.
5. Jika pengguna naik 10x, bottleneck pertama kemungkinan besar adalah
   database tulis tunggal — sebelum itu, tambahkan replika baca dan
   cache Redis untuk query yang sering diulang.

## Kuis
Q: Mengapa aplikasi harus stateless agar mudah di-scale out?
A: Agar request apa pun bisa dilayani server mana pun tanpa kehilangan
   session pengguna. (opsi 1 — benar)
