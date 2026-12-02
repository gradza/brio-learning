const assert = require('assert');
function twoSum(nums, target) {
  const seen = new Map();
  for (let i = 0; i < nums.length; i++) {
    const need = target - nums[i];
    if (seen.has(need)) return [seen.get(need), i];
    seen.set(nums[i], i);
  }
  return null;
}
assert.deepStrictEqual(twoSum([2,7,11,15], 9), [0,1]);
assert.deepStrictEqual(twoSum([3,2,4], 6), [1,2]);
assert.strictEqual(twoSum([1,2,3], 99), null);
const a = new Set([1,2,3,4]), b = new Set([3,4,5,6]);
const iris = [...a].filter(x=>b.has(x)), gab = new Set([...a,...b]), sel = [...a].filter(x=>!b.has(x));
assert.deepStrictEqual(iris, [3,4]); assert.strictEqual(gab.size, 6); assert.deepStrictEqual(sel, [1,2]);
console.log('L49R2 twoSum OK, iris=', iris, 'gabung=', gab.size, 'selisih=', sel);
console.log('L49R2 PASS');
