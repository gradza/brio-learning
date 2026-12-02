const assert = require('assert');
function groupAnagram(words) {
  const m = new Map();
  for (const w of words) { const k = [...w].sort().join(''); if (!m.has(k)) m.set(k, []); m.get(k).push(w); }
  return [...m.values()];
}
const g = groupAnagram(['makan','kaman','naka','buku','kubu','makan']);
assert.strictEqual(g.length, 3); // {makan,kaman,makan} {naka} {buku,kubu} — naka beda kunci (aakn vs aakmn)
assert.deepStrictEqual(g.find(x=>x.includes('makan')).sort(), ['kaman','makan','makan']);
const mhs = new Map([['Ani', new Set(['Mat','Fis'])], ['Budi', new Set(['Mat','Kim'])], ['Cici', new Set(['Fis'])]]);
const ambilMat = [...mhs].filter(([,s])=>s.has('Mat')).map(([n])=>n);
assert.deepStrictEqual(ambilMat, ['Ani','Budi']);
console.log('L49R3 grup=', g.length, 'ambilMat=', ambilMat);
console.log('L49R3 PASS');
