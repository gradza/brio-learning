const assert=require('node:assert');
function hitungFile(node,depth=0){
  console.log('  '.repeat(depth)+node.nama);
  if(node.tipe==='file')return 1;               // base case
  let total=0;
  for(const anak of node.anak??[]) total+=hitungFile(anak,depth+1); // langkah rekursif mengecil
  return total;
}
function totalNilai(d){ if(typeof d==='number')return d; return d.reduce((s,x)=>s+totalNilai(x),0); }
const pohon={nama:'root',tipe:'folder',anak:[
 {nama:'a.txt',tipe:'file'},
 {nama:'sub',tipe:'folder',anak:[{nama:'b.txt',tipe:'file'},{nama:'dalam',tipe:'folder',anak:[{nama:'c.txt',tipe:'file'},{nama:'d.txt',tipe:'file'}]}]},
 {nama:'kosong',tipe:'folder',anak:[]}]};
assert.strictEqual(hitungFile(pohon),4);
assert.strictEqual(totalNilai([1,[2,3],[[4],5]]),15);
assert.strictEqual(totalNilai([]),0);
console.log('562 PASS rekursi 3 tingkat + indentasi kedalaman');
