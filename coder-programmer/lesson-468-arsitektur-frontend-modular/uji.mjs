import { ambilProduk } from "./api.js";
import { rupiah } from "./format.js";
import { renderProduk } from "./ui.js";
import assert from "node:assert";
assert.equal(rupiah(1500000), "Rp1.500.000");
assert.equal(rupiah(500), "Rp500");
const mockFetch = async (url) => {
  assert.equal(url, "/api/produk");
  return { ok: true, json: async () => [{ nama: "Kopi", harga: 25000 }] };
};
const data = await ambilProduk(mockFetch);
assert.equal(data[0].nama, "Kopi");
assert.equal(renderProduk(data[0]), "<li>Kopi — Rp25.000</li>");
console.log("node uji modular: OK");
