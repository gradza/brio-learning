// Aman: data pengguna ditampilkan sebagai TEKS, bukan HTML.
const komentarPengguna = '<img src=x onerror=alert(1)>';
const elemen = document.querySelector('#komentar');
elemen.textContent = komentarPengguna;
// JANGAN: elemen.innerHTML = komentarPengguna;  // payload akan dijalankan
