const assert = require('assert');
function schema(spec) {
  return (obj) => {
    const errors = {};
    for (const [k, rule] of Object.entries(spec)) {
      const v = obj[k];
      if (rule.required && (v === undefined || v === null)) { errors[k] = 'wajib diisi'; continue; }
      if (v === undefined) continue;
      if (rule.type && typeof v !== rule.type) errors[k] = `harus ${rule.type}`;
      else if (rule.min !== undefined && v < rule.min) errors[k] = `minimal ${rule.min}`;
      else if (rule.minLen !== undefined && v.length < rule.minLen) errors[k] = `minimal ${rule.minLen} karakter`;
      else if (rule.pattern && !rule.pattern.test(v)) errors[k] = 'format salah';
    }
    return { ok: Object.keys(errors).length === 0, errors };
  };
}
const userSchema = schema({ nama: { type: 'string', required: true, minLen: 3 }, email: { type: 'string', required: true, pattern: /^[^\s@]+@[^\s@]+$/ }, umur: { type: 'number', min: 0 } });
const a = userSchema({ nama: 'Ani', email: '[EMAIL-REDACTED]', umur: 25 });
const b = userSchema({ email: 'x', umur: -1 });
assert.strictEqual(a.ok, true);
assert.deepStrictEqual(Object.keys(b.errors).sort(), ['email', 'nama', 'umur']);
console.log('L53R2 valid ok, invalid errors =', JSON.stringify(b.errors));
console.log('L53R2 PASS');
