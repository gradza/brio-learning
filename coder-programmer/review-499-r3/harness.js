// Harness simulasi: menjalankan service-worker.js ASLI di vm Node dengan
// mock caches/fetch. JUJUR: bukan DevTools/browser; siklus hidup SW asli,
// header, dan perilaku cache browser tidak dibuktikan di sini.
const fs = require("fs");
const vm = require("vm");
const path = require("path");
const ORIGIN = "https://contoh.test";
const SERVER = {
  "/": [200, "<h1>Beranda utama</h1>"],
  "/index.html": [200, "<h1>Beranda utama</h1>"],
  "/tentang.html": [200, "<h1>Tentang kami</h1>"],
  "/offline.html": [200, "<h1>Kamu sedang offline</h1><button>Coba lagi</button>"],
  "/styles.css": [200, "body{}"],
  "/app.js": [200, "console.log(1)"],
  "/api/data": [200, "{\"ok\":true}"],
};
let online = true;
async function mockFetch(req) {
  if (!online) throw new TypeError("Failed to fetch");
  const url = new URL(typeof req === "string" ? ORIGIN + req : req.url);
  if (typeof req !== "string" && req.method === "POST" && url.pathname === "/api/kupon")
    return new Response("{\"diterima\":true}", { status: 200 });
  const entri = SERVER[url.pathname];
  if (!entri) return new Response("tidak ada", { status: 404 });
  return new Response(entri[1], { status: entri[0] });
}
class MockCache {
  constructor() { this.map = new Map(); }
  kunci(req) { return typeof req === "string" ? ORIGIN + req : req.url; }
  async addAll(urls) { for (const u of urls) { const r = await mockFetch(u); await this.put(u, r); } }
  async put(req, res) { this.map.set(this.kunci(req), { status: res.status, body: await res.text() }); }
  async match(req) {
    const e = this.map.get(this.kunci(req));
    return e ? new Response(e.body, { status: e.status }) : undefined;
  }
}
const cache = new MockCache();
const handlers = {};
const sandbox = {
  console, URL, Response, Promise,
  fetch: mockFetch,
  caches: {
    open: async () => cache,
    match: (req) => cache.match(req),
    keys: async () => ["shell-v1"],
    delete: async () => true,
  },
  self: {
    location: { origin: ORIGIN },
    addEventListener: (nama, fn) => { handlers[nama] = fn; },
  },
};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(path.join(__dirname, "service-worker.js"), "utf8"), sandbox);

async function dispatch(nama, request) {
  const waits = [];
  let respons = null;
  const event = {
    request,
    waitUntil: (p) => waits.push(Promise.resolve(p)),
    respondWith: (p) => { respons = Promise.resolve(p); },
  };
  handlers[nama](event);
  const hasil = respons ? await respons
    : request ? await mockFetch(request) : null; // tak dicegat SW / install
  await Promise.all(waits);
  return hasil;
}
const nav = (p) => ({ url: ORIGIN + p, method: "GET", mode: "navigate" });
(async () => {
  const out = {};
  await dispatch("install", undefined);
  out.precache = [...cache.map.keys()].map((u) => new URL(u).pathname).sort();
  let r = await dispatch("fetch", nav("/"));           // kunjungan online
  out.online_utama = (await r.text()).includes("Beranda utama");
  online = false;
  r = await dispatch("fetch", nav("/"));               // S1 reload utama offline
  out.s1_reload_offline = (await r.text()).includes("Beranda utama");
  r = await dispatch("fetch", nav("/tentang.html"));   // S2 route belum dikunjungi
  const body2 = await r.text();
  out.s2_route_baru_offline = body2.includes("offline") && body2.includes("Coba lagi");
  online = true;
  r = await dispatch("fetch", nav("/tentang.html"));   // S3 online lagi, tak terjebak
  out.s3_online_lagi = (await r.text()).includes("Tentang kami");
  r = await dispatch("fetch", { url: ORIGIN + "/api/kupon", method: "POST", mode: "cors" });
  out.post_status = r.status;
  r = await dispatch("fetch", { url: ORIGIN + "/api/data", method: "GET", mode: "cors" });
  out.get_api_status = r.status;
  r = await dispatch("fetch", { url: ORIGIN + "/hilang.css", method: "GET", mode: "cors", destination: "style" });
  out.statis_404_status = r.status;
  out.kunci_cache = [...cache.map.keys()].map((u) => new URL(u).pathname).sort();
  out.ada_api_di_cache = out.kunci_cache.some((k) => k.startsWith("/api/"));
  out.ada_404_di_cache = out.kunci_cache.includes("/hilang.css");
  console.log(JSON.stringify(out));
})().catch((e) => { console.error(e); process.exit(1); });
