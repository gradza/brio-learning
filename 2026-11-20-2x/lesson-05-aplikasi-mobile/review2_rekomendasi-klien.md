# Putaran 2 — Konsultan Aplikasi Mobile: Rekomendasi untuk 3 Klien

**Pelajaran:** L5 Mobile — Konsep Aplikasi Mobile: Native, Cross-Platform, dan Ekosistemnya
**Review ID:** 1 | **Putaran:** 2 dari 3 | **Tanggal:** 2026-11-20

## Tabel Perbandingan Rekomendasi

| Aspek | Klien 1 — Studio Game Indie (game 3D + AR) | Klien 2 — UMKM Kuliner (katalog & pemesanan) | Klien 3 — Rumah Sakit (aplikasi internal tablet Android) |
|---|---|---|---|
| **Pendekatan** | **Native** (Unity/Unreal dengan build native, atau Swift/Kotlin + ARKit/ARCore) | **Cross-platform** (Flutter atau React Native) | **Native Android** (Kotlin) |
| **Alasan 1** | Performa grafis berat & akses GPU: native memberi akses langsung ke Metal/Vulkan dan frame rate stabil untuk 3D + AR | Satu basis kode untuk Android + iOS: tim kecil (2 orang) tidak perlu menulis 2 aplikasi | Integrasi perangkat medis tertentu butuh API/SDK Android yang dalam; native memberi akses hardware & driver penuh |
| **Alasan 2** | Akses intensif kamera, sensor gerak, ARKit/ARCore: fitur AR terbaru selalu hadir dulu di SDK native | Waktu & biaya: rilis ke dua platform sekaligus, promo yang sering berubah cukup diubah sekali | Keamanan data pasien (rekam medis): kontrol penuh atas enkripsi, penyimpanan lokal, dan kebijakan MDM/enterprise |
| **Alasan 3** | Game 3D punya kebutuhan performa per-frame yang ketat; lapisan abstraksi cross-platform menambah overhead | Fitur standar (katalog, keranjang, pemesanan) sudah sangat didukung framework cross-platform | Target hanya tablet Android staf: tidak ada kebutuhan iOS, jadi keunggulan "satu kode dua platform" tidak relevan |
| **Platform target** | Android + iOS (dua build native dari satu proyek Unity/Unreal) | Android + iOS | Android saja (tablet staf medis) |
| **Distribusi** | Play Store + App Store (wajib lewat review toko) | Play Store + App Store | Distribusi internal/enterprise (Managed Google Play / MDM), bukan toko publik |
| **Tantangan ekosistem** | Proses review App Store ketat & lama; optimasi per-perangkat (fragmentasi GPU Android) | Review toko ganda & pedoman pembayaran (komisi in-app purchase); fragmentasi ukuran layar Android | Fragmentasi perangkat Android (berbagai vendor tablet, versi OS); pembaruan aplikasi harus terkontrol via MDM agar tidak mengganggu shift kerja |

## Rekomendasi Singkat per Klien

**1. Studio game indie — Native.**
Game 3D dengan AR adalah kasus klasik di mana performa dan akses hardware adalah segalanya. Unity/Unreal tetap menghasilkan build native per platform, sehingga tim mendapat akses penuh ke GPU, ARKit/ARCore, dan sensor. Biaya pengembangan lebih tinggi, tetapi kompromi performa pada game berat akan langsung terasa oleh pemain dan merusak rating.

**2. UMKM kuliner — Cross-platform (Flutter/React Native).**
Kebutuhan bisnisnya adalah kecepatan rilis ke dua platform dengan tim dan anggaran kecil, dan fiturnya standar. Satu basis kode memangkas waktu pengembangan hampir setengahnya, dan promo yang sering berubah bisa diperbarui sekali untuk semua pengguna. Tidak ada kebutuhan hardware berat yang membenarkan dua aplikasi native.

**3. Rumah sakit — Native Android.**
Aplikasi internal satu platform dengan tuntutan keamanan dan integrasi perangkat medis: native Android (Kotlin) adalah pilihan tepat. Distribusi lewat MDM/Managed Google Play menghindari toko publik dan memberi kontrol penuh atas siapa yang memasang dan kapan aplikasi diperbarui. Cross-platform tidak menambah nilai karena tidak ada target iOS.

## Kesimpulan

- **Native wajib dipilih** ketika performa mentah, akses hardware/SDK terbaru, atau keamanan tingkat sistem menjadi penentu — contohnya game 3D/AR, aplikasi medis, atau aplikasi yang memakai sensor dan API platform secara intensif.
- **Cross-platform lebih unggul** ketika tujuannya menjangkau Android dan iOS secepat dan semurah mungkin dengan fitur standar dan tim kecil — contohnya aplikasi bisnis, katalog, dan pemesanan.
- **Risiko terbesar jika salah memilih:** memilih cross-platform untuk aplikasi yang ternyata butuh performa/akses hardware dalam (game berat) berarti harus menulis ulang sebagian besar kode secara native di tengah jalan — biaya dan waktu membengkak dua kali; sebaliknya memilih native ganda untuk aplikasi bisnis sederhana berarti membayar dua kali lipat pengembangan dan pemeliharaan tanpa manfaat yang dirasakan pengguna.
