// Util bersama murni (tanpa state, tanpa impor fitur): dipakai checkout+promosi.
export function normalisasiKupon(kode) { return String(kode).trim().toUpperCase(); }
export function validasiKupon(kode) {
  const k = normalisasiKupon(kode);
  return /^[A-Z0-9-]{4,16}$/.test(k) ? { valid: true, kode: k } : { valid: false, kode: k };
}
