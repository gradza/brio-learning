// L44 ronde 2 — test untuk hitungDiskon (dijalankan CI di PR fitur-diskon)
const { test } = require('node:test');
const assert = require('node:assert');
const { hitungDiskon } = require('../diskon.js');

test('diskon normal: 10% dari 100000 = 90000', () => {
  assert.strictEqual(hitungDiskon(100000, 10), 90000);
});

test('batas bawah: diskon 0% harga tetap', () => {
  assert.strictEqual(hitungDiskon(100000, 0), 100000);
});

test('batas atas: diskon 100% harga menjadi 0', () => {
  assert.strictEqual(hitungDiskon(100000, 100), 0);
});

test('input tidak valid harus throw RangeError', () => {
  assert.throws(() => hitungDiskon(100000, 150), RangeError);
  assert.throws(() => hitungDiskon(100000, -5), RangeError);
  assert.throws(() => hitungDiskon(-5000, 10), RangeError);
});
