const assert = require('assert');
function frekuensi(teks) {
  const kata = teks.toLowerCase().replace(/[^\w\s]/g, '').split(/\s+/).filter(Boolean);
  const map = new Map();
  for (const k of kata) map.set(k, (map.get(k) ?? 0) + 1);
  return { map, unik: new Set(kata) };
}
const { map, unik } = frekuensi("Belajar coding itu seru, belajar coding itu menyenangkan dan seru");
assert.strictEqual(map.get('belajar'), 2);
assert.strictEqual(map.get('seru'), 2);
assert.strictEqual(map.get('coding'), 2);
assert.strictEqual(unik.size, 6); // belajar,coding,itu,seru,menyenangkan,dan = 6 (bukan 7)
const top = [...map.entries()].sort((a,b)=>b[1]-a[1]).slice(0,3);
console.log('L49R1 unik=', unik.size, 'top3=', JSON.stringify(top));
console.log('L49R1 PASS');
