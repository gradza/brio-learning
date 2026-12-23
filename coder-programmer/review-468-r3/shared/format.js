export const formatHarga = (n) => "Rp" + n.toLocaleString("id-ID");
export const getStatusProduk = (p) => ({ hampirHabis: p.stok <= 3, adaDiskon: p.diskon > 0 });
