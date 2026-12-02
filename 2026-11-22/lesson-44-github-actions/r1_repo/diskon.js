// L44 ronde 2 — fungsi diskon (commit perbaikan: validasi input ditambahkan,
// check PR kembali HIJAU)
function hitungDiskon(harga, persen) {
  if (typeof harga !== 'number' || typeof persen !== 'number'
    || !Number.isFinite(harga) || !Number.isFinite(persen)) {
    throw new TypeError('harga dan persen harus berupa angka');
  }
  if (harga < 0) {
    throw new RangeError('harga tidak boleh negatif');
  }
  if (persen < 0 || persen > 100) {
    throw new RangeError('persen harus antara 0 dan 100');
  }
  return harga - (harga * persen) / 100;
}
module.exports = { hitungDiskon };
