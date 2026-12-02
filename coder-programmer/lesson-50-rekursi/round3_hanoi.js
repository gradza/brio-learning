const assert = require('assert');
function hanoi(n, dari='A', ke='C', bantu='B', langkah=[]) {
  if (n===1) { langkah.push(`${dari}->${ke}`); return langkah; }
  hanoi(n-1, dari, bantu, ke, langkah); langkah.push(`${dari}->${ke}`); hanoi(n-1, bantu, ke, dari, langkah);
  return langkah;
}
function permutasi(n) { return n<=1 ? 1 : n*permutasi(n-1); }
function sumTail(n, acc=0) { return n===0 ? acc : sumTail(n-1, acc+n); }
assert.strictEqual(hanoi(3).length, 7);
assert.strictEqual(hanoi(4).length, 15);
assert.strictEqual(permutasi(4), 24);
assert.strictEqual(sumTail(100), 5050);
console.log('L50R3 hanoi3=7 langkah, hanoi4=15, permutasi4=24, sum1..100=5050');
console.log('L50R3 PASS');
