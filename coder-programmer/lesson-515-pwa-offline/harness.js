// Harness Node untuk menguji logika handler service-worker.js TANPA browser.
// Mock: self.addEventListener, Cache Storage, dan fetch (online/offline).
// Ini menguji logika handler-nya saja — bukan registrasi SW, bukan DevTools,
// bukan perilaku cache HTTP browser asli.
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const listeners = {};
let online = true;

function normalizeKey(req) {
  const raw = typeof req === "string" ? req : req.url;
  if (raw.startsWith("./")) return "/" + raw.slice(2);
  if (raw === "./") return "/";
  try { return new URL(raw).pathname; } catch { return raw; }
}

class MockCache {
  constructor() { this.store = new Map(); }
  async addAll(urls) {
    for (const u of urls) {
      const res = await globalThis.fetch({ url: "http://localhost" + normalizeKey(u), method: "GET" });
      this.store.set(normalizeKey(u), await res.text());
    }
  }
  async put(req, res) { this.store.set(normalizeKey(req), await res.text()); }
  async match(req) {
    const body = this.store.get(normalizeKey(req));
    return body === undefined ? undefined : new Response(body, { status: 200 });
  }
}

const cacheMap = new Map();
globalThis.caches = {
  async open(name) {
    if (!cacheMap.has(name)) cacheMap.set(name, new MockCache());
    return cacheMap.get(name);
  },
  async match(req) {
    for (const cache of cacheMap.values()) {
      const hit = await cache.match(req);
      if (hit) return hit;
    }
    return undefined;
  },
  async keys() { return [...cacheMap.keys()]; },
  async delete(name) { return cacheMap.delete(name); },
};

globalThis.fetch = async (req) => {
  if (!online) throw new TypeError("Failed to fetch (offline simulasi)");
  const p = normalizeKey(req);
  if (p === "/api/notes") {
    return new Response(JSON.stringify([{ title: "Belanja" }, { title: "Rapat" }]),
      { status: 200, headers: { "Content-Type": "application/json" } });
  }
  return new Response(`ISI ${p}`, { status: 200 });
};

globalThis.self = {
  addEventListener: (type, fn) => { listeners[type] = fn; },
  skipWaiting: async () => {},
  clients: { claim: async () => {} },
};

const swCode = fs.readFileSync(path.join(__dirname, "service-worker.js"), "utf8");
vm.runInThisContext(swCode, { filename: "service-worker.js" });
assert.ok(listeners.install && listeners.activate && listeners.fetch, "3 handler terdaftar");

async function dispatchFetch(url, mode = "cors") {
  let promised;
  listeners.fetch({
    request: { url, method: "GET", mode },
    respondWith: (p) => { promised = p; },
  });
  return promised;
}

(async () => {
  // Install saat online -> app shell ter-precache.
  let installDone;
  listeners.install({ waitUntil: (p) => { installDone = p; } });
  await installDone;
  const shell = cacheMap.get("shell-v1");
  for (const p of ["/index.html", "/styles.css", "/app.js", "/manifest.webmanifest", "/offline.html"]) {
    assert.ok(shell.store.has(p), `app shell harus memuat ${p}`);
  }
  console.log("install: app shell ter-precache (index/styles/app/manifest/offline)");

  // API online -> network-first mengambil segar dan menyimpan cache.
  let res = await dispatchFetch("http://localhost/api/notes");
  assert.strictEqual(res.status, 200);
  assert.ok((await res.text()).includes("Belanja"));
  console.log("API online: network-first -> data segar + tersimpan ke cache");

  // Offline: shell dari cache, API dari cache, halaman tak dikenal -> offline.html.
  online = false;
  res = await dispatchFetch("http://localhost/index.html", "navigate");
  assert.strictEqual(await res.text(), "ISI /index.html");
  res = await dispatchFetch("http://localhost/styles.css");
  assert.strictEqual(await res.text(), "ISI /styles.css");
  console.log("offline: index.html + styles.css dilayani dari cache shell");

  res = await dispatchFetch("http://localhost/api/notes");
  assert.strictEqual(res.status, 200);
  assert.strictEqual(res.headers.get("X-From-Cache"), "1");
  assert.ok((await res.text()).includes("Rapat"));
  console.log("offline: /api/notes fallback ke cache (X-From-Cache: 1)");

  res = await dispatchFetch("http://localhost/api/belum-pernah");
  assert.strictEqual(res.status, 503);
  console.log("offline: API tanpa cache -> 503 JSON jujur");

  res = await dispatchFetch("http://localhost/halaman-asing", "navigate");
  assert.strictEqual(await res.text(), "ISI /offline.html");
  console.log("offline: navigasi asing -> offline.html dari cache");

  console.log("OK harness: semua assert handler service worker lulus.");
})().catch((err) => { console.error(err); process.exit(1); });
