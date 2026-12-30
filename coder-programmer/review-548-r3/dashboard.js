// 3 kartu independen, Promise.allSettled, finally per kartu, muat ulang per kartu.
export async function muatKartu(fetchFn, url, tampil) {
  tampil({ status: "loading", pesan: "Memuat...", tombolNonaktif: true });
  try {
    const res = await fetchFn(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    tampil({ status: "sukses", jumlah: data.length, tigaPertama: data.slice(0, 3) });
    return { status: "fulfilled", value: data };
  } catch (e) {
    tampil({ status: "gagal", pesan: e.message, tombolMuatUlang: true });
    return { status: "rejected", reason: e };
  } finally {
    tampil({ status: "selesai", tombolNonaktif: false });
  }
}
export const muatSemua = (fetchFn, kartu) =>
  Promise.allSettled(kartu.map((k) => muatKartu(fetchFn, k.url, k.tampil)));
