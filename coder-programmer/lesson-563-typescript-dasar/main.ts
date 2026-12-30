type StatusStok = "Habis" | "Menipis" | "Tersedia";
interface Produk { id: number; nama: string; harga: number; stok: number; }
function labelStok(p: Produk): StatusStok {
  if (p.stok <= 0) return "Habis";
  if (p.stok <= 5) return "Menipis";
  return "Tersedia";
}
const contoh: Produk[] = [
  { id: 1, nama: "Kopi", harga: 18000, stok: 0 },
  { id: 2, nama: "Teh", harga: 12000, stok: 3 },
  { id: 3, nama: "Gula", harga: 15000, stok: 20 },
];
// Kesalahan tipe yang SENGAJA dicoba lalu diperbaiki (dikomentari agar file jalan):
// const salah: Produk = { id: 4, nama: "Susu", harga: "9000", stok: 2 };
// tsc akan menolak: Type 'string' is not assignable to type 'number' (harga).
const hasil = contoh.map(labelStok);
if (JSON.stringify(hasil) !== JSON.stringify(["Habis","Menipis","Tersedia"])) throw new Error("labelStok salah: "+hasil);
console.log("563 PASS", hasil.join(","));
