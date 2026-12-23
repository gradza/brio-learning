Antar-fitur hanya lewat index.js (public API); deep import dilarang dan divalidasi otomatis.
Util murni tanpa state (validasi kupon, format rupiah) tinggal di shared/, bukan milik satu fitur.
Data server promosi dimiliki hook/query fitur promosi (queryKey sendiri), bukan store global.
Rute laporan yang berat di-lazy via dynamic import agar bundel awal tetap kecil.
