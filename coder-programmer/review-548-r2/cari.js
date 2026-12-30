// Logika Pencarian Pengguna: validasi, AbortController, response.ok, finally.
export function buatPencari(fetchFn, tampil) {
  let controller = null;
  return async function cari(idMentah) {
    const id = Number(idMentah);
    if (!idMentah || !Number.isInteger(id) || id <= 0) {
      tampil({ status: "validasi", pesan: "ID harus angka positif." });
      return;
    }
    controller?.abort();               // batalkan permintaan sebelumnya
    controller = new AbortController();
    tampil({ status: "loading", tombolNonaktif: true });
    try {
      const res = await fetchFn(`https://jsonplaceholder.typicode.com/users/${id}`,
        { signal: controller.signal });
      if (res.status === 404) { tampil({ status: "error", pesan: "Pengguna tidak ditemukan" }); return; }
      if (!res.ok) { tampil({ status: "error", pesan: `Error server HTTP ${res.status}` }); return; }
      const u = await res.json();
      tampil({ status: "sukses", nama: u.name, email: u.email, kota: u.address.city });
    } catch (e) {
      if (e.name !== "AbortError") tampil({ status: "error", pesan: "Error jaringan" });
    } finally {
      tampil({ status: "selesai", tombolNonaktif: false });  // loading selalu mati
    }
  };
}
