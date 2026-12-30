# Review 521 r2 — CI/CD Mobile dua jalur (reviewId 401)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: distribusi tanpa needs tetap terkirim saat test gagal — perbaikan?

**Jawaban benar: opsi indeks 1** — Menjadikan distribusi bergantung pada keberhasilan lint, test, dan build melalui needs, sehingga artefak hanya terkirim jika semua gerbang kualitas lolos. PR = analyze+test+build-debug tanpa secret/distribusi; tag v*.*.* = gerbang sama lalu rilis + artefak aplikasi-<tag>-<sha> retensi 7 hari; secret hanya secrets.* di job rilis karena PR (termasuk fork) tidak boleh menyentuh kunci signing. Simulasi lokal, bukan run GitHub nyata.
