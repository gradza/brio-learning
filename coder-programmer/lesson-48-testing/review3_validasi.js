// L48 Review 3 — Validasi pendaftaran (fungsi murni, untuk unit test).
function validasiEmail(email) {
  if (typeof email !== 'string') return false;
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}
function validasiPassword(password) {
  return typeof password === 'string' && password.length >= 8;
}
module.exports = { validasiEmail, validasiPassword };
