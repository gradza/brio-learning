# Hasil uji handler (simulasi, jujur)

Tanpa DevTools/browser: logika `fetch` handler di `service-worker.js`
disimulasikan ulang di harness Python (`main.py`) yang mencerminkan
percabangan yang sama, plus pemeriksaan statis isi berkas SW.
Ini membuktikan logika percabangan, BUKAN perilaku browser asli
(registrasi SW, scope, update lifecycle tetap perlu uji browser).

| # | Kasus | Mode | Jaringan | Hasil simulasi | Lulus |
|---|---|---|---|---|---|
| 1 | Buka halaman saat offline | navigate | gagal | `offline.html` dari cache (HTML) | ya |
| 2 | Buka halaman saat online | navigate | berhasil | respons network asli | ya |
| 3 | Minta gambar/API saat offline | non-navigate (image) | gagal, tidak di cache | error jaringan diteruskan, BUKAN HTML offline | ya |
