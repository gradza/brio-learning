# Lesson 598 — Message Queue dan Background Job yang Andal

Track: Backend & API. Latihan: simulasikan antrean lima job email dengan
satu duplikat dan satu job gagal sekali; worker retry maksimal tiga kali
dan melewati duplikat dengan set ID selesai.

## Yang dikerjakan (`main.py`, stdlib-only)

Antrean 5 entri (job-1..job-4, dengan job-2 muncul dua kali sebagai
duplikat). `jalankan_worker` memproses dengan `deque`: ID yang sudah ada
di set `selesai` dilewati; kegagalan `ConnectionError` (job-3 pada
percobaan pertama) mengantrekan ulang job sampai batas 3 percobaan.
Pekerjaan lambat (kirim email) berjalan di worker, bukan di request HTTP.

Hasil run: job-1, job-2 terkirim; duplikat job-2 dilewati; job-3 gagal
sekali lalu terkirim pada percobaan ke-2; job-4 terkirim. Assert nyata:
4 ID unik masing-masing tepat sekali, log duplikat ada, percobaan job-3
== 2 dan tidak ada job melebihi 3 percobaan. `python3 main.py` → PASS.

## Kuis

"Consumer disebut idempotent apabila..." Pilihan: 0 memproses secepat
mungkin, 1 memproses pesan yang sama berulang kali memberi hasil akhir
yang sama, 2 tidak pernah menulis log, 3 hanya berjalan sekali sehari.

**Jawaban: indeks 1 — memproses pesan yang sama berulang kali memberi
hasil akhir yang sama.** Karena antrean umumnya at-least-once (pesan bisa
terkirim ulang), consumer harus aman terhadap pengulangan — di sini set
ID selesai memastikan email duplikat tidak terkirim dua kali.
