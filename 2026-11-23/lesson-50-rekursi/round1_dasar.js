const assert = require('assert');
const faktorial = n => n <= 1 ? 1 : n * faktorial(n-1);
const fibMemo = (() => { const m = new Map([[0,0],[1,1]]);
  const f = n => { if (!m.has(n)) m.set(n, f(n-1)+f(n-2)); return m.get(n); }; return f; })();
function sumNested(a) { return a.reduce((s,x)=> s + (Array.isArray(x) ? sumNested(x) : x), 0); }
assert.strictEqual(faktorial(5), 120);
assert.strictEqual(fibMemo(10), 55);
assert.strictEqual(sumNested([1,[2,3],[4,[5]]]), 15);
console.log('L50R1 faktorial5=120 fib10=55 sumNested=15');
console.log('L50R1 PASS');
