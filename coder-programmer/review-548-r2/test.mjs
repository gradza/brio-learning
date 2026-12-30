import { buatPencari } from "./cari.js";
import assert from "node:assert";

const hasil = [];
const tampil = (x) => hasil.push(x);
const mockFetch = async (url, { signal }) => {
  if (url.endsWith("/999")) return { status: 404, ok: false };
  if (url.endsWith("/2")) await new Promise((_, rej) =>
    signal.addEventListener("abort", () => rej(Object.assign(new Error("aborted"), { name: "AbortError" }))));
  return { status: 200, ok: true, json: async () => ({ name: "Leanne", email: "[EMAIL-REDACTED]", address: { city: "Gwenborough" } }) };
};
const cari = buatPencari(mockFetch, tampil);
await cari("");                                    // validasi, tanpa fetch
assert.strictEqual(hasil.at(-1).status, "validasi");
await cari("1");
assert.strictEqual(hasil.find((h) => h.status === "sukses").nama, "Leanne");
assert.strictEqual(hasil.at(-1).tombolNonaktif, false);
await cari("999");
assert.strictEqual(hasil.find((h) => h.pesan === "Pengguna tidak ditemukan").status, "error");
const p1 = cari("2"); const p2 = cari("1");       // klik cepat: yang lama dibatalkan
await Promise.all([p1, p2]);
assert.strictEqual(hasil.filter((h) => h.status === "sukses").length, 2);
console.log("548 r2 PASS (mock fetch; offline/DevTools tidak diuji di VM)");
