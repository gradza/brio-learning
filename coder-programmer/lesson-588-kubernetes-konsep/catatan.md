# 588 — Konsep Kubernetes: Pod, Deployment, dan Service
Track: DevOps & Cloud | 26 Des 2026

## Konsep (kata sendiri)
Kubernetes adalah orkestrator container: memutuskan container berjalan di mana, menghidupkan lagi yang mati, menambah salinan saat beban naik — berguna untuk sistem besar, berlebihan untuk satu aplikasi kecil di satu VPS. Pod unit terkecil (biasanya satu container). Deployment menyatakan keadaan diinginkan (mis. 3 replika image tertentu) dan terus menyamakan keadaan nyata dengan keinginan itu. Service adalah pintu stabil yang meneruskan permintaan ke salah satu Pod sehat, sehingga Pod boleh datang-pergi.

## Latihan & uji
main.py memodelkan alur pengguna -> Service -> salah satu dari 3 Pod (round-robin terbukti menyebar), satu Pod mati -> rekonsiliasi menggantinya, replicas 3->5->2, dan ganti versi v1->v2. Assert lulus. Jawaban latihan: Pod mati diganti otomatis agar jumlah tetap 3; replicas=5 membuat dua Pod tambahan dan Service membagi ke lima-limanya.

## Kuis
Q: Tugas utama Deployment di Kubernetes?
A: Menjaga jumlah dan versi Pod sesuai keadaan yang diinginkan. Alasan: Deployment adalah deklarasi keinginan; controller-nya yang mengejar kesamaan terus-menerus.

## Refleksi
Inti Kubernetes adalah loop rekonsiliasi: nyatakan keinginan, sistem mengejarnya — bukan perintah imperatif satu-satu.

## Catatan jujur
SIMULASI Python stdlib: tidak ada cluster/kubectl sungguhan. Lokal, tanpa commit GitHub.
