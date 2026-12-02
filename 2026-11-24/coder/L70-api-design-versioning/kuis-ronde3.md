# L70 Kuis Ronde 3 (baru)
Q1: Apa fungsi Idempotency-Key pada POST?
A1: Menjamin kirim ulang (retry) tidak membuat data ganda. Terverifikasi ronde3-test.js.
Q2: Status code saat rate limit terlampaui?
A2: 429 Too Many Requests.
Q3: Mengapa GET tidak butuh idempotency key?
A3: GET sudah idempotent & aman (tidak mengubah data) menurut definisi HTTP.
