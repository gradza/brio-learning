const batasLulus=75;
function olah(dataMentah,batas){
 const daftarNama=[],daftarNilai=[];
 for(const entri of dataMentah.split(',')){
  const [nama,nilai]=entri.trim().split(':');
  const n=nama.trim(); daftarNama.push(n[0].toUpperCase()+n.slice(1).toLowerCase());
  daftarNilai.push(Number(nilai));
 }
 const lulus=daftarNama.filter((_,i)=>daftarNilai[i]>=batas);
 const rata=daftarNilai.reduce((a,b)=>a+b,0)/daftarNilai.length;
 let idx=0; daftarNilai.forEach((v,i)=>{if(v>daftarNilai[idx])idx=i});
 return [`Siswa lulus: ${lulus.join(' | ')}`,`Rata-rata kelas: ${rata.toFixed(1)}`,`Nilai tertinggi: ${daftarNama[idx]} (${daftarNilai[idx]})`];
}
const data="  nina:78 , BUDI:92, sari:65 , Dimas:88 , rina:75 , Andi:59 , maya:95 , Tono:81  ";
const hasil=olah(data,batasLulus); hasil.forEach(x=>console.log(x));
console.assert(hasil[0]==='Siswa lulus: Nina | Budi | Dimas | Rina | Maya | Tono');
console.assert(hasil[1]==='Rata-rata kelas: 79.1'&&hasil[2]==='Nilai tertinggi: Maya (95)');
console.log(olah(data,85)[0]);
console.log('OK 417 r3');
