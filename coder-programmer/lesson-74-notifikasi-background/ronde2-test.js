// L74 Ronde 2 — latihan BARU: beberapa pengingat terjadwal + batalkan satu + daftar aktif
const assert = require('assert');
class Penjadwal {
  constructor() { this.aktif = new Map(); this.terkirim = []; }
  jadwalkan(id, pesan, detik) {
    const t = setTimeout(() => { this.terkirim.push(id); this.aktif.delete(id); }, detik * 1000);
    this.aktif.set(id, { pesan, timer: t });
  }
  batalkan(id) { const p = this.aktif.get(id); if (!p) return false; clearTimeout(p.timer); this.aktif.delete(id); return true; }
  daftarAktif() { return [...this.aktif.keys()]; }
}
async function main() {
  const s = new Penjadwal();
  s.jadwalkan('a', 'Belajar coding', 1);
  s.jadwalkan('b', 'Minum air', 2);
  s.jadwalkan('c', 'Olahraga', 3);
  assert.deepStrictEqual(s.daftarAktif().sort(), ['a', 'b', 'c']);
  assert.strictEqual(s.batalkan('b'), true); // batalkan pengingat b
  assert.strictEqual(s.batalkan('b'), false); // sudah dibatalkan
  await new Promise((r) => setTimeout(r, 3500));
  assert.deepStrictEqual(s.terkirim.sort(), ['a', 'c']); // b tidak pernah terkirim
  assert.deepStrictEqual(s.daftarAktif(), []);
  console.log('Terjadwal a,b,c -> b dibatalkan -> terkirim: a,c saja.');
  console.log('PASS Ronde 2: jadwalkan banyak + batalkan + daftar aktif benar.');
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
