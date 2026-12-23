// State server: daftar produk milik backend, frontend hanya menyalinnya.
export async function fetchProducts() {
  const res = await fetch("/api/products");
  if (!res.ok) throw new Error("gagal memuat produk");
  return res.json();
}
