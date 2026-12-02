# L76 Kuis Ronde 2 (baru)
Q1: Mengapa Deployment butuh Service?
A1: IP Pod berubah saat Pod dibuat ulang; Service memberi alamat & load balancing stabil.
Q2: Apa itu rolling update?
A2: Mengganti Pod lama ke image baru satu demi satu agar layanan tetap jalan tanpa downtime.
Q3: Apa perintah mengubah jumlah replika?
A3: kubectl scale deployment <nama> --replicas=<n> (atau ubah replicas di YAML lalu apply).
