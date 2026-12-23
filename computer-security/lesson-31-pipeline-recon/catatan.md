# Pipeline Recon (id 31, Tools)

subfinder (pasif) -> httpx (hidup) -> katana (URL) -> nuclei (pola). Scope filter sebelum tahap aktif, rate limit sopan eksplisit, output per tahap tersimpan, temuan nuclei = sinyal awal wajib validasi manual.

Latihan: `main.py` (3 ronde assert, lab lokal/defensif, tanpa target eksternal).

Kuis pelajaran — jawaban saya: Agar tidak membanjiri target in-scope, tidak memicu blokir atau WAF, dan hasil tetap andal serta etis
