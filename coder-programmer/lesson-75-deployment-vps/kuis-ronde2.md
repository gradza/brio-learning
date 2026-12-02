# L75 Kuis Ronde 2 (baru)
Q1: Mengapa aplikasi produksi tidak dijalankan dengan `node app.js` langsung di SSH?
A1: Mati saat SSH ditutup / crash tanpa restart; PM2/systemd menjaga tetap jalan.
Q2: Apa fungsi `max_memory_restart` di ecosystem.config.js?
A2: Restart otomatis bila pemakaian memori melewati batas (mencegah memory leak menumpuk).
Q3: Bagaimana mengecek aplikasi masih hidup setelah deploy?
A3: Health check: curl endpoint + `pm2 status` / `pm2 logs`.
