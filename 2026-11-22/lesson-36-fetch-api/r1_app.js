// L36 — Fetch API dan Async/Await (Web Frontend)
// Halaman r1_pengguna.html: ambil daftar pengguna, tampilkan "Memuat" saat menunggu,
// tampilkan nama+email, tampilkan pesan error jika permintaan gagal.
async function muatPengguna() {
  const statusEl = document.getElementById('status');
  const errorEl = document.getElementById('error');
  const daftarEl = document.getElementById('daftar');
  statusEl.textContent = 'Memuat...';
  try {
    const res = await fetch('https://jsonplaceholder.typicode.com/users');
    if (!res.ok) throw new Error(`Gagal memuat data (HTTP ${res.status})`);
    const data = await res.json();
    statusEl.textContent = '';
    for (const u of data) {
      const li = document.createElement('li');
      li.textContent = `${u.name} — ${u.email}`;
      daftarEl.appendChild(li);
    }
  } catch (err) {
    statusEl.textContent = '';
    errorEl.hidden = false;
    errorEl.textContent = `Terjadi error: ${err.message}. Coba lagi nanti.`;
  }
}
muatPengguna();
