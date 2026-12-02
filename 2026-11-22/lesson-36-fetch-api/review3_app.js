// L36 Review 3 — "Postingan per Pengguna" (browser)
// Dropdown pengguna 1-10 + tombol; loading + tombol dinonaktifkan selama fetch;
// response.ok dicek + Error dilempar manual; catch menampilkan error + 'Coba Lagi';
// finally menyembunyikan status loading. Hasil kosong -> pesan khusus.
const pilihEl = document.getElementById('pilih-pengguna');
const tombolEl = document.getElementById('tombol-tampil');
const statusEl = document.getElementById('status');
const errorEl = document.getElementById('error');
const ulangEl = document.getElementById('tombol-ulang');
const daftarEl = document.getElementById('daftar');

async function muatPostingan() {
  const id = pilihEl.value;
  statusEl.textContent = 'Memuat postingan...';
  errorEl.hidden = true;
  ulangEl.hidden = true;
  tombolEl.disabled = true; // cegah klik ganda selama memuat
  daftarEl.innerHTML = '';
  try {
    const res = await fetch(`https://jsonplaceholder.typicode.com/posts?userId=${id}`);
    if (!res.ok) throw new Error(`Gagal memuat data (HTTP ${res.status})`);
    const posts = await res.json();
    if (posts.length === 0) {
      statusEl.textContent = 'Tidak ada postingan untuk pengguna ini.';
      return;
    }
    statusEl.textContent = '';
    for (const p of posts) {
      const kartu = document.createElement('div');
      kartu.className = 'kartu';
      kartu.innerHTML = `<h3>${p.title}</h3><p>${p.body}</p>`;
      daftarEl.appendChild(kartu);
    }
  } catch (err) {
    errorEl.hidden = false;
    errorEl.textContent = `Terjadi error: ${err.message}`;
    ulangEl.hidden = false;
  } finally {
    statusEl.textContent = ''; // loading selalu disembunyikan
    tombolEl.disabled = false;
  }
}
tombolEl.addEventListener('click', muatPostingan);
ulangEl.addEventListener('click', muatPostingan);
