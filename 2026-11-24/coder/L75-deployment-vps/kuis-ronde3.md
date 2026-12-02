# L75 Kuis Ronde 3 (baru)
Q1: Mengapa memakai `npm ci` saat deploy, bukan `npm install`?
A1: npm ci memakai package-lock.json persis — build di server sama dengan di laptop.
Q2: Mengapa secret disimpan di .env, bukan di kode?
A2: Agar tidak bocor ke Git; server diisi secret-nya sendiri saat deploy.
Q3: Apa itu zero-downtime deployment?
A3: Versi baru naik tanpa mematikan layanan (ganti port lalu alihkan proxy Nginx).
