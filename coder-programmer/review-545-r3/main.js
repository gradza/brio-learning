function ringkasLog(logs) {
  const error = [];
  for (const baris of logs) {
    const i = baris.indexOf(":");
    if (i < 0) continue;
    const level = baris.slice(0, i).trim().toLowerCase();
    const pesan = baris.slice(i + 1).trim();
    if (level === "error" && pesan) error.push(pesan);
  }
  if (!error.length) return "Tidak ada error.";
  return `${error.length} error ditemukan:\n` +
    error.map((p, i) => `${i + 1}. ${p}`).join("\n");
}
const assert = require("node:assert");
const contoh = [" INFO : Server mulai ", "error: Database gagal: koneksi ditolak",
  "ERROR: Timeout", "baris rusak", "warning: Memori hampir penuh"];
assert.strictEqual(ringkasLog(contoh),
  "2 error ditemukan:\n1. Database gagal: koneksi ditolak\n2. Timeout");
assert.strictEqual(ringkasLog([]), "Tidak ada error.");
assert.strictEqual(ringkasLog(["rusak", "error:  ", ""]), "Tidak ada error.");
assert.deepStrictEqual(contoh.length, 5); // masukan tidak diubah
// Kuis
const hasil = "  Apel,, pisang , ,MANGGA ".split(",")
  .map(s => s.trim().toLowerCase()).filter(Boolean).join("|");
assert.strictEqual(hasil, "apel|pisang|mangga");
console.log("545 r3 PASS");
