# Checklist Rilis Pertama — Aplikasi "CatatKu" (satu halaman)

## 1. Identitas aplikasi
- [ ] Nama: CatatKu — Pencatat Harian
- [ ] Package name / bundle ID: id.brio.catatku (tidak bisa diganti setelah rilis pertama)
- [ ] Akun developer: Google Play Console + Apple Developer, terverifikasi, 2FA aktif
- [ ] Kategori: Produktivitas; rating usia diisi jujur

## 2. Versi
- [ ] versionName 1.0.0, versionCode 1 (naik monoton tiap unggahan)
- [ ] Artefak rilis: AAB (Play) / IPA (App Store), build release bukan debug
- [ ] Catatan rilis (release notes) bahasa Indonesia + Inggris, maks. 500 karakter

## 3. Cadangan kunci signing
- [ ] Upload key + keystore dibuat, kata sandi di password manager
- [ ] Cadangan keystore di 2 lokasi terpisah (mis. drive terenkripsi + media offline)
- [ ] Play App Signing diaktifkan; sertifikat sidik jari SHA-1/SHA-256 dicatat
- [ ] Uji: kehilangan upload key = proses reset ke Google, bukan akhir dunia — tapi tetap hindari

## 4. Materi toko (store listing)
- [ ] Ikon 512×512, feature graphic 1024×500
- [ ] Screenshot ponsel min. 2 (idealnya 4–8) dari build asli, bukan mockup menyesatkan
- [ ] Deskripsi singkat 80 karakter + deskripsi penuh
- [ ] Email dukungan + URL kebijakan privasi yang bisa diakses publik

## 5. Deklarasi data
- [ ] Data Safety (Play) / Privacy Nutrition Label (Apple): data apa dikumpulkan, dibagikan, dienkripsi
- [ ] Deklarasi izin sensitif (lokasi, notifikasi) dengan justifikasi
- [ ] Target API level sesuai syarat toko tahun berjalan

## 6. Rilis bertahap + metrik
- [ ] Jalur: internal testing → closed testing → produksi bertahap 5% → 20% → 50% → 100%
- [ ] Jeda min. 24 jam antar tahap sambil memantau metrik
- [ ] Metrik dipantau: crash-free users, ANR rate, rating rata-rata, uninstall rate
- [ ] Ambang HALT (hentikan rollout): crash-free < 99.0% ATAU ANR > 0.5% ATAU rating turun > 0.5 bintang dalam 24 jam
- [ ] Rencana rollback: halt rollout + rilis perbaikan versionCode baru (tidak bisa menurunkan versi)
