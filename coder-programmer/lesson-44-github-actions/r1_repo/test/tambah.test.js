// L44 — test untuk fungsi tambah (dijalankan CI)
const { test } = require('node:test');
const assert = require('node:assert');
const { tambah } = require('../tambah.js');

test('tambah 2 dan 3 menghasilkan 5', () => {
  assert.strictEqual(tambah(2, 3), 5);
});

test('tambah bilangan negatif', () => {
  assert.strictEqual(tambah(-1, 1), 0);
});
