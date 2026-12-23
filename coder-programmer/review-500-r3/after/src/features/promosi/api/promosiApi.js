// Data server promosi: pemiliknya fitur promosi, bukan store global.
export async function ambilPromosiAktif() {
  const r = await fetch("/api/promosi/aktif");
  if (!r.ok) throw new Error("gagal ambil promosi");
  return r.json();
}
