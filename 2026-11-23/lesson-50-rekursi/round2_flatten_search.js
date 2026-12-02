const assert = require('assert');
function flatten(a) { const out=[]; for (const x of a) Array.isArray(x) ? out.push(...flatten(x)) : out.push(x); return out; }
function binSearch(a, t, lo=0, hi=a.length-1) {
  if (lo > hi) return -1;
  const mid = Math.floor((lo+hi)/2);
  return a[mid]===t ? mid : a[mid] < t ? binSearch(a,t,mid+1,hi) : binSearch(a,t,lo,mid-1);
}
assert.deepStrictEqual(flatten([1,[2,[3,4],5],6]), [1,2,3,4,5,6]);
assert.strictEqual(binSearch([1,3,5,7,9,11], 7), 3);
assert.strictEqual(binSearch([1,3,5,7,9,11], 8), -1);
console.log('L50R2 flatten=', flatten([1,[2,[3]]]).length, 'binSearch 7 -> 3, 8 -> -1');
console.log('L50R2 PASS');
