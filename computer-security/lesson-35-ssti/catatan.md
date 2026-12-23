# SSTI (id 35)

Input dirender sebagai template -> dievaluasi server. Deteksi {{7*7}}->49; {{7*'7'}}: Jinja2 7777777 vs Twig 49; sintaks lain ${} #{} *{}. Eskalasi via config/__class__/__subclasses__ ke RCE (konsep saja di sini). Cegah: template statis + data sebagai placeholder, sandbox, batasi objek konteks. Refleksi apa adanya = bukan SSTI.

Latihan: `main.py` 3 ronde assert, lab lokal/defensif, tanpa target eksternal.
