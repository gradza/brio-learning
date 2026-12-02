const assert = require('assert');
class ValidationError extends Error { constructor(field, msg) { super(msg); this.field = field; this.status = 422; } }
class NotFoundError extends Error { constructor(msg) { super(msg); this.status = 404; } }
function validasiUser(b) {
  const err = [];
  if (!b.nama || b.nama.trim().length < 3) err.push(new ValidationError('nama', 'nama minimal 3 karakter'));
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(b.email || '')) err.push(new ValidationError('email', 'email tidak valid'));
  if (typeof b.umur !== 'number' || b.umur < 0 || b.umur > 120) err.push(new ValidationError('umur', 'umur 0-120'));
  if (!b.password || b.password.length < 8) err.push(new ValidationError('password', 'password minimal 8 karakter'));
  return err;
}
const ok = validasiUser({ nama: 'Brio', email: '[EMAIL-REDACTED]', umur: 3, password: 'rahasia123' });
const bad = validasiUser({ nama: 'Bo', email: 'bukan-email', umur: 200, password: '123' });
assert.strictEqual(ok.length, 0);
assert.strictEqual(bad.length, 4);
assert.strictEqual(bad[0].status, 422);
console.log('L53R1 valid=0 error, tidak valid=4 error:', bad.map(e => e.field).join(','));
console.log('L53R1 PASS');
