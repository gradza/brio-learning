// Daftarkan service worker (hanya di konteks aman / localhost).
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("./service-worker.js");
}
