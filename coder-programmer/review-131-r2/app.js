if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js');
fetch('data.json').then(r => r.json()).then(produk => {
  document.querySelector('#katalog').textContent =
    produk.map(p => `${p.nama}: Rp${p.harga}`).join('\n');
});
