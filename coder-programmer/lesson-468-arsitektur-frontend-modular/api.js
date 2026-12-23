// Lapisan data: satu-satunya yang tahu fetch/URL.
export async function ambilProduk(fetchFn = fetch) {
  const r = await fetchFn("/api/produk");
  if (!r.ok) throw new Error("HTTP " + r.status);
  return r.json();
}
