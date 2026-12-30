const assert=require('node:assert');
function firstDuplicate(a){const seen=new Set();for(const x of a){if(seen.has(x))return x;seen.add(x);}return null;}
function freq(words){const m=new Map();for(const w of words)m.set(w,(m.get(w)??0)+1);return m;}
assert.strictEqual(firstDuplicate([2,5,1,2,3]),2);
assert.strictEqual(firstDuplicate([1,2,3]),null);
assert.strictEqual(firstDuplicate([]),null);
assert.strictEqual(firstDuplicate([7,7]),7);
const f=freq(["apel","jeruk","apel","mangga","jeruk","apel"]);
assert.strictEqual(f.get("apel"),3);assert.strictEqual(f.size,3);
console.log("561 PASS firstDuplicate O(n) waktu, O(n) ruang; lookup Set/Map rata-rata O(1)");
