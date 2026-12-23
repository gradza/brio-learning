# ffuf & Wordlist (id 39)

FUZZ di URL/header/body; mulai wordlist kecil (common.txt), spesifik menyusul. Filter -mc status, -fs ukuran, -fw kata untuk 404 kustom. Bertanggung jawab: thread 5-10, -rate 20/jeda, rekursi bertahap, hanya lab/in-scope. Kandidat divalidasi manual (browser/Burp) sebelum disimpulkan; filter ukuran bisa ikut menyaring temuan nyata (403 /admin) — catat risikonya.

Latihan: `main.py` 3 ronde assert, lab lokal/defensif, tanpa target eksternal.
