function rekap(dataMentah){
 const namaSiswa=[],nilaiSiswa=[];
 for(const bagian of dataMentah.split(';')){
  const b=bagian.trim(); if(!b) continue;
  const [nama,nilai]=b.split('=');
  const n=nama.trim(); namaSiswa.push(n[0].toUpperCase()+n.slice(1).toLowerCase());
  nilaiSiswa.push(Number(nilai));
 }
 const rata=nilaiSiswa.reduce((a,b)=>a+b,0)/nilaiSiswa.length;
 let idx=0; nilaiSiswa.forEach((v,i)=>{if(v>nilaiSiswa[idx])idx=i});
 const lulus=namaSiswa.filter((_,i)=>nilaiSiswa[i]>=75);
 return `Rata-rata: ${rata} | Tertinggi: ${namaSiswa[idx]} (${nilaiSiswa[idx]}) | Lulus: ${lulus.join(' | ')}`;
}
const hasil=rekap(' Andi=85; budi=62 ; CITRA=91; Dedi=74 ; eka=58 ');
console.log(hasil);
console.assert(hasil==='Rata-rata: 74 | Tertinggi: Citra (91) | Lulus: Andi | Citra');
console.log(rekap(' Andi=85; budi=62 ; CITRA=91; Dedi=84 ; eka=58 ')); // berubah
console.assert('10,20,30'.split(',')[1]+5==='205');
console.log('OK 417 r2');
