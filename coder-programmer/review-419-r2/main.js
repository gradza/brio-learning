import infoPerpustakaan,{daftarBuku} from './data.js';
import {tambahBuku,perbaruiStok,ringkasBuku,hitungTotalStok} from './perpustakaan.js';
const [b1,b2,...sisa]=daftarBuku;
let daftar=tambahBuku(daftarBuku,{id:5,judul:'Data',penulis:'E',stok:4,kategori:{nama:'CS',rak:'A2'}});
daftar=daftar.map(b=>b.id===1?perbaruiStok(b,10):b);
console.log(infoPerpustakaan,b1.judul,b2.judul,'sisa',sisa.length);
daftar.forEach(b=>console.log(ringkasBuku(b)));
console.log('total stok',hitungTotalStok(...daftar));
console.assert(daftarBuku.length===4&&daftarBuku[0].stok===3);
const p={alamat:{kota:'Bandung'}}; const s={...p}; s.alamat.kota='Jakarta';
console.assert(p.alamat.kota==='Jakarta'); // spread dangkal
console.log('OK 419 r2');
