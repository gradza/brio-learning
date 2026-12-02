// L75 — konfigurasi PM2 (process manager): restart otomatis bila crash
module.exports = {
  apps: [{ name: 'hello-world', script: 'app.js', instances: 1, autorestart: true,
           watch: false, max_memory_restart: '200M',
           env: { NODE_ENV: 'production', PORT: 3000 } }],
};
