// L48 — Testing: Unit, Integrasi, dan End-to-End (System Design & Karier)
// Fitur: hitung total belanja sederhana (dipakai unit test + integration test).
function hitungTotal(items) {
  // items: [{harga, jumlah}]
  return items.reduce((t, i) => t + i.harga * i.jumlah, 0);
}
module.exports = { hitungTotal };
