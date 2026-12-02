# Pelajaran 5 — Konsep Aplikasi Mobile: Native, Cross-Platform, dan Ekosistemnya

## Tabel perbandingan 3 aplikasi yang sering dipakai

| Aplikasi | Platform tersedia | Fitur utama | Dugaan: Native / Cross-platform | Alasan |
|---|---|---|---|---|
| WhatsApp | Android, iOS, Web/Desktop | Chat, panggilan suara/video, grup, status, enkripsi end-to-end | Native (per platform) | Performa panggilan real-time, akses kamera/mikrofon/notifikasi yang dalam, dan riwayat pengembangan terpisah Android (Kotlin/Java) dan iOS (Swift). Versi Web/Desktop adalah pendamping, bukan aplikasi utama. |
| Spotify | Android, iOS, Web, Desktop | Streaming musik, playlist, podcast, mode offline, rekomendasi | Cross-platform untuk UI + native untuk audio | Satu pengalaman UI yang konsisten di banyak platform, dengan lapisan native untuk pemutaran audio, caching offline, dan integrasi sistem (mis. CarPlay / Android Auto). |
| Gojek | Android, iOS | Ojek/taksi online, pesan-antar makanan, pembayaran, peta real-time | Cross-platform (Flutter/React Native) + modul native | Banyak fitur dengan UI yang sama di Android & iOS dan rilis cepat, sementara peta, GPS, dan pembayaran memakai modul native. Gojek dikenal memakai Flutter untuk sebagian aplikasinya. |

Catatan: dugaan di atas adalah analisis dari perilaku dan arsitektur yang terlihat dari luar — verifikasi pastinya butuh dokumentasi resmi / lowongan engineering perusahaan.

## Ide aplikasi sederhana saya
**Nama ide: "BelajarHarian" — pengingat & pelacak belajar coding 8x sehari.**
- Fitur: daftar 8 pelajaran hari ini, centang selesai, streak, XP, pengingat 06:00–19:30.
- Platform yang dipilih: **Cross-platform dengan Flutter** — satu basis kode untuk Android & iOS, UI konsisten, rilis lebih cepat, dan cukup untuk kebutuhan ini (tidak butuh performa grafis berat atau akses hardware yang sangat dalam). Jika nanti butuh performa native khusus, modul itu bisa ditambahkan secara native.

## Kuis
Pertanyaan: Apa perbedaan utama antara aplikasi native dan aplikasi cross-platform?
Jawaban benar: **Aplikasi native dibuat khusus untuk satu platform, sedangkan cross-platform memakai satu basis kode untuk beberapa platform** (opsi 2).
