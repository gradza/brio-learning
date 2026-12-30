type Props = { nama: string; harga: number; stok: number };
export function KartuProduk({ nama, harga, stok }: Props) {
  return (
    <article>
      <h3>{nama}</h3>
      <p>Rp{harga.toLocaleString("id-ID")}</p>
      <p>{stok === 0 ? "Habis" : `Stok ${stok}`}</p>
    </article>
  );
}
export default function Daftar() {
  const produk = [
    { id: 1, nama: "Kopi", harga: 18000, stok: 10 },
    { id: 2, nama: "Teh", harga: 12000, stok: 0 },
    { id: 3, nama: "Gula", harga: 15000, stok: 5 },
    { id: 4, nama: "Susu", harga: 9000, stok: 2 },
  ];
  return <section>{produk.map((p) => <KartuProduk key={p.id} nama={p.nama} harga={p.harga} stok={p.stok} />)}</section>;
}
