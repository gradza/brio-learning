# V2 Pelajaran 5 — Aplikasi Mobile (lebih sulit dari Ronde 1)

Ronde 1: 3 aplikasi, dugaan tanpa kriteria. Ronde 2: 5 aplikasi + kriteria penilaian
eksplisit (1-5) + matriks keputusan untuk ide aplikasi sendiri.

## Kriteria dugaan native vs cross-platform
- **N**: ada fitur yang butuh akses hardware/OS sangat dalam (panggilan real-time, audio low-latency, peta/GPS intensif) dan tim platform terpisah yang terdokumentasi.
- **C**: UI identik di Android & iOS, rilis serentak, dan perusahaan mengumumkan pemakaian Flutter/React Native.
- Skor keyakinan: 1 = tebakan, 5 = ada bukti publik kuat.

## Tabel perbandingan 5 aplikasi

| Aplikasi | Platform | Fitur utama | Dugaan | Keyakinan | Bukti / alasan |
|---|---|---|---|---|---|
| WhatsApp | Android, iOS, Web, Desktop | Chat, panggilan suara/video, grup, status, E2EE | Native | 5 | Panggilan real-time + E2EE butuh integrasi OS dalam; pengembangan Android & iOS terpisah sejak awal; Web/Desktop hanya pendamping. |
| Spotify | Android, iOS, Web, Desktop | Streaming, playlist, podcast, offline | Cross-platform UI + native audio | 4 | UI konsisten lintas platform; lapisan audio/offline memakai kode native per platform. |
| Gojek | Android, iOS | Ojek, pesan-antar, pembayaran, peta real-time | Cross-platform (Flutter) | 4 | Gojek mengumumkan pemakaian Flutter untuk sebagian besar aplikasi konsumennya; peta/GPS memakai modul native. |
| Telegram | Android, iOS, Web, Desktop | Chat cepat, channel, bot, file besar | Native | 4 | Dikenal sangat cepat & ringan; klien Android/iOS ditulis native terpisah (TDLib + UI native) demi performa dan ukuran kecil. |
| YouTube | Android, iOS, Web, TV | Video streaming, rekomendasi, live | Native + Web | 4 | Pemutar video butuh decoding hardware & DRM per platform; UI Web memakai teknologi web, aplikasi mobile native. |

## Matriks keputusan — ide aplikasi "BelajarHarian"
Kebutuhan: daftar 8 pelajaran, centang selesai, streak, XP, pengingat 06:00–19:30, notifikasi lokal.
| Kriteria | Bobot | Flutter (cross) | Native 2x |
|---|---|---|---|
| Kecepatan rilis ke 2 platform | 30% | 5 | 2 |
| Biaya pengembangan | 25% | 5 | 2 |
| Akses notifikasi lokal & penyimpanan | 20% | 4 | 5 |
| Performa grafis berat | 10% | 4 | 5 |
| Risiko tampil beda antar platform | 15% | 4 | 5 |
| **Skor tertimbang** | 100% | **4.55** | **3.35** |

Keputusan V2: **Flutter** — skor 4.55 vs 3.35. Alasan: tidak butuh grafis berat,
notifikasi lokal didukung plugin, satu basis kode mempercepat rilis. Jika nanti
butuh pemutar video berat atau sensor khusus, tambahkan modul native.

## Kuis
Jawaban benar: aplikasi native dibuat khusus untuk satu platform, sedangkan
cross-platform memakai satu basis kode untuk beberapa platform.
