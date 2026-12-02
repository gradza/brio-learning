# L67 Kuis Ronde 3 (baru)
Q1: Bagaimana agar state DaftarBelanja tidak hilang saat refresh?
A1: Simpan ke localStorage di useEffect dan muat saat inisialisasi useState.
   Terverifikasi simulasi file di ronde3-test.js (simpan -> muat -> state pulih).
Q2: Apa beda useState dan variabel biasa (let)?
A2: Perubahan useState memicu render ulang; variabel biasa tidak.
Q3: Mengapa key={it.id} penting pada list?
A3: Agar React melacak tiap item saat tambah/hapus/edit tanpa salah render.
