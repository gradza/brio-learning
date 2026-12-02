// L36 Review 2 — "Blog Mini + Komentar" (browser)
// 8 postingan + komentar per postingan (cache: klik kedua hanya toggle, tanpa fetch ulang).
// Tombol komentar dinonaktifkan + "Memuat komentar..." selama memuat; response.ok
// dicek karena fetch tidak menolak Promise untuk 404/500 (hanya gagal jaringan).
const cacheKomentar = new Map();

async function ambilJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Gagal memuat data (HTTP ${res.status})`);
  return res.json();
}

async function muatPostingan() {
  const statusEl = document.getElementById('status');
  const errorEl = document.getElementById('error');
  const tombolEl = document.getElementById('tombol-ulang');
  const daftarEl = document.getElementById('daftar');
  statusEl.textContent = 'Memuat postingan...';
  errorEl.hidden = true;
  tombolEl.hidden = true;
  try {
    const posts = await ambilJson('https://jsonplaceholder.typicode.com/posts?_limit=8');
    statusEl.textContent = '';
    daftarEl.innerHTML = '';
    for (const p of posts) {
      const kartu = document.createElement('div');
      kartu.className = 'kartu';
      kartu.innerHTML = `<h3>${p.title}</h3><p>${p.body.slice(0, 120)}...</p>`;
      const tombol = document.createElement('button');
      tombol.textContent = 'Lihat Komentar';
      const wadah = document.createElement('div');
      tombol.addEventListener('click', async () => {
        if (wadah.dataset.tampil === '1') {
          wadah.hidden = true;
          wadah.dataset.tampil = '0';
          tombol.textContent = 'Lihat Komentar';
          return;
        }
        if (!cacheKomentar.has(p.id)) {
          tombol.disabled = true;
          tombol.textContent = 'Memuat komentar...';
          try {
            const komentar = await ambilJson(`https://jsonplaceholder.typicode.com/posts/${p.id}/comments`);
            cacheKomentar.set(p.id, komentar);
          } catch (err) {
            tombol.disabled = false;
            tombol.textContent = 'Lihat Komentar';
            wadah.textContent = `Gagal memuat komentar: ${err.message}`;
            wadah.hidden = false;
            wadah.dataset.tampil = '1';
            return;
          }
          tombol.disabled = false;
        }
        const komentar = cacheKomentar.get(p.id);
        wadah.innerHTML = `<p><b>${komentar.length} komentar</b></p>` +
          komentar.slice(0, 2).map((k) => `<p><b>${k.name}</b>: ${k.body.slice(0, 80)}...</p>`).join('');
        wadah.hidden = false;
        wadah.dataset.tampil = '1';
        tombol.textContent = 'Sembunyikan Komentar';
      });
      kartu.append(tombol, wadah);
      daftarEl.appendChild(kartu);
    }
  } catch (err) {
    statusEl.textContent = '';
    errorEl.hidden = false;
    errorEl.textContent = `Terjadi error: ${err.message}`;
    tombolEl.hidden = false;
    tombolEl.onclick = muatPostingan;
  }
}
muatPostingan();
