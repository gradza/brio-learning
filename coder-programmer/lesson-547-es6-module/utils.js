export function hitungTotal(items){return items.reduce((s,i)=>s+i.harga*i.jumlah,0);}
export function formatRupiah(n){return 'Rp'+n.toLocaleString('id-ID');}
