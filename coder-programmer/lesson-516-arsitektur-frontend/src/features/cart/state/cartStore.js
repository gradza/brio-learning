// State lokal: isi keranjang sebelum checkout hanya hidup di browser
// (disimpan ke localStorage agar tahan refresh, belum jadi pesanan server).
const KEY = "cart-draft";
export function loadCart() {
  try { return JSON.parse(localStorage.getItem(KEY)) ?? []; }
  catch { return []; }
}
export function saveCart(items) {
  localStorage.setItem(KEY, JSON.stringify(items));
}
