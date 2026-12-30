import { muatKartu, muatSemua } from "./dashboard.js";
import assert from "node:assert";

const keadaan = { users: [], posts: [], albums: [] };
const mock = async (url) => url.includes("tidak-ada")
  ? { ok: false, status: 404 }
  : { ok: true, status: 200, json: async () => [{ t: 1 }, { t: 2 }, { t: 3 }, { t: 4 }] };
const kartu = [
  { url: "https://jsonplaceholder.typicode.com/users", tampil: (h) => keadaan.users.push(h) },
  { url: "https://jsonplaceholder.typicode.com/tidak-ada", tampil: (h) => keadaan.posts.push(h) },
  { url: "https://jsonplaceholder.typicode.com/albums", tampil: (h) => keadaan.albums.push(h) },
];
await muatSemua(mock, kartu);
assert.strictEqual(keadaan.users.find((h) => h.status === "sukses").jumlah, 4);
assert.strictEqual(keadaan.albums.find((h) => h.status === "sukses").tigaPertama.length, 3);
assert.strictEqual(keadaan.posts.find((h) => h.status === "gagal").pesan, "HTTP 404");
// muat ulang kartu gagal saja dengan URL benar -> pulih, kartu lain tak disentuh
const sebelum = keadaan.users.length;
await muatKartu(mock, "https://jsonplaceholder.typicode.com/posts", (h) => keadaan.posts.push(h));
assert.strictEqual(keadaan.posts.at(-2).status, "sukses");
assert.strictEqual(keadaan.users.length, sebelum);
console.log("548 r3 PASS (mock fetch)");
