// L44 ronde 3 — test untuk fungsi kurang (dijalankan CI di PR fitur/tambah-fungsi)
const { test } = require('node:test');
const assert = require('node:assert');
const { kurang } = require('../kurang.js');

test('kurang 5 dan 3 menghasilkan 2', () => {
  assert.strictEqual(kurang(5, 3), 2);
});

test('kurang dengan hasil negatif: 0 kurang 5 = -5', () => {
  assert.strictEqual(kurang(0, 5), -5);
});
