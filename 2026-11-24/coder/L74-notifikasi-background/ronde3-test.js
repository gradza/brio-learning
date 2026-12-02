// L74 Ronde 3 — latihan BARU: background task berkala (simulasi) + batasan OS
// Simulasi: tugas latar sinkronisasi tiap 60 dtk, tapi OS hanya mengizinkan jendela singkat.
const assert = require('assert');
const log = [];
function backgroundTask(nama, durasiMs, batasOsMs) {
  // OS mematikan tugas yang melebihi batas (contoh iOS ~30 dtk, di sini disimulasikan 100ms)
  if (durasiMs > batasOsMs) { log.push(`${nama}: DIMATIKAN OS (butuh ${durasiMs}ms > batas ${batasOsMs}ms)`); return false; }
  log.push(`${nama}: selesai dalam ${durasiMs}ms`); return true;
}
assert.strictEqual(backgroundTask('sinkronisasi-cepat', 50, 100), true);
assert.strictEqual(backgroundTask('sinkronisasi-berat', 500, 100), false);
assert.strictEqual(backgroundTask('upload-foto', 90, 100), true);
console.log(log.join('\n'));
console.log('PASS Ronde 3: background task harus singkat; yang berat dimatikan OS — pakai WorkManager/BackgroundFetch.');
