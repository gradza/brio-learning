// Daftarkan service worker, lalu ambil data dari API.
// Saat offline, service worker menjawab /api/notes dari cache (network-first
// dengan fallback), jadi daftar tetap tampil walau datanya mungkin basi.
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("service-worker.js");
}

async function loadNotes() {
  const status = document.getElementById("status");
  const list = document.getElementById("notes");
  try {
    const res = await fetch("/api/notes");
    const notes = await res.json();
    status.textContent = res.headers.get("X-From-Cache")
      ? "Offline — menampilkan data cache terakhir."
      : "Online — data terbaru.";
    list.innerHTML = notes.map((n) => `<li>${n.title}</li>`).join("");
  } catch {
    status.textContent = "Tidak ada koneksi dan belum ada cache data.";
  }
}

loadNotes();
