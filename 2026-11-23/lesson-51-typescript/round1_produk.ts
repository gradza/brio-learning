interface Produk { id: number; nama: string; harga: number; stok?: number }
function totalHarga(items: Produk[]): number { return items.reduce((s, p) => s + p.harga, 0); }
function diskon(p: Produk, persen: number): number { return p.harga * (1 - persen / 100); }
const katalog: Produk[] = [
  { id: 1, nama: "Kopi", harga: 25000 },
  { id: 2, nama: "Teh", harga: 15000, stok: 10 },
  { id: 3, nama: "Gula", harga: 12000, stok: 0 },
];
const total = totalHarga(katalog);
if (total !== 52000) throw new Error("total salah: " + total);
if (diskon(katalog[0], 20) !== 20000) throw new Error("diskon salah");
console.log("L51R1 total=52000 diskon Kopi 20% = 20000");
console.log("L51R1 PASS");
