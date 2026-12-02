// L48 Review 3 — 2 unit test validasi pendaftaran.
// Termasuk edge case: password tepat 8 karakter harus LOLOS.
const assert = require('node:assert');
const { validasiEmail, validasiPassword } = require('./review3_validasi.js');

// Unit test 1: validasi email
assert.strictEqual(validasiEmail('[EMAIL-REDACTED]'), true);
assert.strictEqual(validasiEmail('ani.example.com'), false, 'tanpa @ harus tidak valid');
assert.strictEqual(validasiEmail('ani@'), false, 'tanpa domain harus tidak valid');
assert.strictEqual(validasiEmail(''), false, 'email kosong tidak valid');
console.log('Unit test 1 OK: validasi email (valid + 3 kasus tidak valid)');

// Unit test 2: validasi password (termasuk edge case tepat 8 karakter)
assert.strictEqual(validasiPassword('1234567'), false, '7 karakter harus ditolak');
assert.strictEqual(validasiPassword('12345678'), true, 'tepat 8 karakter harus LOLOS (edge case)');
assert.strictEqual(validasiPassword('kata-sandi-panjang'), true);
assert.strictEqual(validasiPassword(''), false);
console.log('Unit test 2 OK: validasi password (7 ditolak, 8 tepat lolos, panjang lolos)');
console.log('L48 Review 3 — unit test: 2/2 LOLOS');
