# 137 R2 — CI/CD Mobile
Adaptasi jujur: tidak push ke GitHub / tidak build Flutter asli; workflow YAML ditulis nyata
dan semantik `needs` disimulasikan+di-assert lokal. Perbedaan run: test gagal membuat quality
failure dan build skipped sehingga tidak ada artifact; run hijau menghasilkan artifact
app-release-apk (retensi 7 hari). Pemisahan job dengan needs lebih aman daripada satu job
panjang karena build rusak tidak pernah diproduksi/diupload, dan kegagalan terisolasi per job.
Kuis: penyebabnya job build tanpa dependensi sehingga jalan paralel; perbaikannya
`needs: [test]` agar build menunggu dan hanya jalan jika test sukses.
