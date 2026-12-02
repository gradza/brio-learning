// L68 Ronde 1 — fetch NYATA jsonplaceholder + simulasi useParams('/pengguna/3')
const assert = require('assert');
async function main() {
  const daftar = await (await fetch('https://jsonplaceholder.typicode.com/users')).json();
  assert.strictEqual(daftar.length, 10);
  console.log('Daftar pengguna (10):', daftar.map((u) => u.name).join(', '));
  // simulasi useParams: parse ':id' dari path
  const path = '/pengguna/3';
  const m = path.match(/^\/pengguna\/(\d+)$/);
  const params = { id: m[1] }; // = useParams()
  assert.strictEqual(params.id, '3');
  const u = await (await fetch(`https://jsonplaceholder.typicode.com/users/${params.id}`)).json();
  console.log(`Detail /pengguna/${params.id}: nama=${u.name}, email=${u.email}, perusahaan=${u.company.name}`);
  assert.strictEqual(u.id, 3);
  assert.strictEqual(u.name, 'Clementine Bauch');
  console.log('PASS Ronde 1: fetch daftar 10 pengguna + detail id=3 via useParams benar (data live).');
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
