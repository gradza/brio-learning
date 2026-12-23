# 438 Observability Backend
- Log = peristiwa, metrik = agregat angka, trace = perjalanan satu request. Correlation/request ID menghubungkan log lintas layanan.
- Jangan log token/password; redaksi di middleware. Log JSON agar bisa dicari mesin.
- Kuis: fungsi correlation ID = menghubungkan log satu request yang melewati beberapa layanan.
