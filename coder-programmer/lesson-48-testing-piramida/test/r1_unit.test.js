// L48 — 3 unit test untuk hitungTotal (paling bawah piramida: cepat, paling banyak)
const { test } = require('node:test');
const assert = require('node:assert');
const { hitungTotal } = require('../r1_total.js');

test('satu item: 2 x 50000 = 100000', () => {
  assert.strictEqual(hitungTotal([{ harga: 50000, jumlah: 2 }]), 100000);
});

test('beberapa item dijumlahkan', () => {
  assert.strictEqual(
    hitungTotal([{ harga: 10000, jumlah: 3 }, { harga: 25000, jumlah: 1 }]),
    55000
  );
});

test('keranjang kosong = 0', () => {
  assert.strictEqual(hitungTotal([]), 0);
});
