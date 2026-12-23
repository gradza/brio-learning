// Review 432 r2 - unit test nyata untuk logika murni validasi kata sandi.
const assert = require("assert");
function kataSandiValid(pw) {
  return typeof pw === "string" && pw.length >= 8 && /[0-9]/.test(pw);
}
let lulus = 0;
function cek(nama, aktual, harap) { assert.strictEqual(aktual, harap, nama); lulus++; }
cek("tepat 8 + angka (batas)", kataSandiValid("abcdefg1"), true);
cek("7 karakter + angka (di bawah batas)", kataSandiValid("abcdef1"), false);
cek("8 karakter tanpa angka", kataSandiValid("abcdefgh"), false);
cek("panjang + angka", kataSandiValid("kataSandi123"), true);
cek("kosong", kataSandiValid(""), false);
cek("bukan string", kataSandiValid(null), false);
console.log(`unit test validasi kata sandi: ${lulus}/6 lulus`);
console.log("432 r2 OK");
