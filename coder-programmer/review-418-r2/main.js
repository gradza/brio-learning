// Prediksi: Previous memutar ulang E2, antrean E3,E4,E5, puncak riwayat E1
const antrean=['E1','E2','E3','E4'], riwayat=[];
const putar=()=>{ if(!antrean.length) return console.log('Antrean kosong');
 const e=antrean.shift(); riwayat.push(e); console.log('Putar',e); };
putar(); putar(); antrean.push('E5');
console.log('Berikutnya (peek):',antrean[0]??'kosong');
const previous=()=>{ if(!riwayat.length) return console.log('Riwayat kosong');
 console.log('Previous memutar ulang',riwayat.pop()); };
previous();
console.log('Antrean tersisa',antrean,'puncak riwayat',riwayat.at(-1));
console.assert(JSON.stringify(antrean)==='["E3","E4","E5"]'&&riwayat.at(-1)==='E1');
console.log('OK 418 r2');
