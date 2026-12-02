# L44 — CI/CD dengan GitHub Actions (DevOps & Cloud)
# Ringkasan materi: CI = setiap push langsung diuji otomatis; CD = lanjut ke deployment.
# Workflow = file YAML di .github/workflows, pemicu (push/PR ke main), jobs di runner,
# langkah checkout -> setup runtime -> install dependensi -> tes. Test gagal = PR
# tidak bisa digabung. Rahasia simpan di Secrets repo, bukan di kode.
# Latihan (r1_repo/ + r1_simulasi_ci.py): repo kecil (tambah.js + test), workflow
# ci.yml (checkout@v4, setup-node@v4, npm ci, npm test). Simulasi lokal langkah CI:
# hijau -> sengaja rusak (a-b) -> merah -> perbaiki -> hijau.
# Batasan jujur: tanpa remote GitHub — tidak ada push sungguhan dan tidak ada tab
# Actions yang diamati; yang dibuktikan adalah langkah-langkah workflow yang sama
# dijalankan lokal di repo git (init + commit dilakukan di r1_repo).
# Kuis Space: file workflow disimpan di folder .github/workflows (jawaban benar).
