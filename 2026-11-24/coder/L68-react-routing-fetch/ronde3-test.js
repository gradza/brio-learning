// L68 Ronde 3 — latihan BARU: halaman posts per pengguna (nested route /pengguna/:id/posts)
const assert = require('assert');
async function main() {
  const id = 1;
  const posts = await (await fetch(`https://jsonplaceholder.typicode.com/users/${id}/posts`)).json();
  assert.strictEqual(posts.length, 10);
  assert.ok(posts.every((p) => p.userId === 1));
  console.log(`Pengguna 1 punya ${posts.length} posts; judul pertama: "${posts[0].title}"`);
  // nested route match
  const m = '/pengguna/1/posts'.match(/^\/pengguna\/(\d+)\/posts$/);
  assert.strictEqual(m[1], '1');
  console.log('Nested route /pengguna/:id/posts ter-parse: id=1. OK');
  console.log('PASS Ronde 3: nested route + data posts per pengguna terverifikasi.');
}
main().catch((e) => { console.error('GAGAL:', e.message); process.exit(1); });
