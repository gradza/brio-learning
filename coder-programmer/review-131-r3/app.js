if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js');
fetch('data.json').then(r=>r.json()).then(d=>{document.querySelector('#daftar').textContent=d.map(x=>x.nama).join('\n')});
