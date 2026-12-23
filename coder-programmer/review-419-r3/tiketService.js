export const tambahKeKeranjang=(keranjang,tiket)=>[...keranjang,{...tiket,jumlah:1}];
export const ubahJumlah=(keranjang,id,jumlahBaru)=>keranjang.map(t=>t.id===id?{...t,jumlah:jumlahBaru}:t);
export const hitungTotal=keranjang=>keranjang.reduce((a,{harga,jumlah=1})=>a+harga*jumlah,0);
