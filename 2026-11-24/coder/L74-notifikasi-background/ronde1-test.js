// L74 Ronde 1 — simulasi alur izin + local notification 10 detik (timer NYATA) + izin ditolak
const assert = require('assert');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function jadwalkan({ izinDiberikan }) {
  // langkah 1: minta izin
  const izin = izinDiberikan ? 'granted' : 'denied';
  if (izin !== 'granted') return { status: 'Izin notifikasi ditolak — pengingat tidak dijadwalkan' };
  // langkah 2: jadwalkan local notification 10 detik kemudian
  const t0 = Date.now();
  await new Promise((res) => setTimeout(() => res(), 10000));
  return { status: 'Pengingat dijadwalkan 10 detik lagi', terkirimSetelahMs: Date.now() - t0 };
}
async function main() {
  const ditolak = await jadwalkan({ izinDiberikan: false });
  assert.strictEqual(ditolak.status, 'Izin notifikasi ditolak — pengingat tidak dijadwalkan');
  console.log('Kasus izin ditolak:', ditolak.status);
  console.log('Menunggu 10 detik (timer nyata)...');
  const ok = await jadwalkan({ izinDiberikan: true });
  console.log('Kasus izin diberikan:', ok.status, `| terkirim setelah ${ok.terkirimSetelahMs}ms`);
  assert.ok(ok.terkirimSetelahMs >= 10000 && ok.terkirimSetelahMs < 10500);
  console.log('PASS Ronde 1: alur izin + local notification 10 dtk (timer nyata) benar.');
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
