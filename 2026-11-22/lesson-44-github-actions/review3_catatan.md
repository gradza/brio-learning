# Catatan — L44 ronde 3: CI sebagai gerbang PR

## Job mana yang gagal
Job **test** yang gagal pada Checks PR pertama (1 dari 8 test gagal: "kurang dengan
hasil negatif: 0 kurang 5 = -5" — `Math.abs(a - b)` menghilangkan tanda hasil,
mengembalikan 5, bukan -5). Job **lint** tetap hijau sepanjang PR (sintaks +
format semua file .js lolos). Setelah perbaikan (hapus `Math.abs`), kedua job
hijau dan merge diizinkan (gate `review3_ci_gate.py` exit 0).

## Mengapa PR tidak boleh di-merge saat merah
Karena check merah berarti ada bukti otomatis bahwa kode merusak perilaku yang
sudah dijanjikan test: di sini, fungsi kurang mengembalikan nilai positif untuk
kasus yang seharusnya negatif — bug nyata yang akan masuk main dan dipakai semua
orang bila di-merge paksa. Merge saat merah membatalkan seluruh tujuan CI:
menangkap kesalahan sebelum menjadi versi bersama.

## Risiko bila Branch Protection tidak diaktifkan
Tanpa Branch Protection (required status checks test + lint), siapa pun bisa
me-merge PR merah dengan satu klik — sengaja atau tidak sengaja — dan main
langsung rusak tanpa ada yang menghentikan. Di repo ini perlindungan itu
disimulasikan oleh `review3_ci_gate.py` (merge hanya dijalankan bila exit 0);
di GitHub sungguhan: Settings > Branches > main > "Require status checks to
pass before merging" (centang test + lint) + "Require branches to be up to date".
Tanpa itu, CI hanya jadi pajangan: laporannya merah tapi tidak menghalangi apa pun.

## Bukti
- Branch `fitur/tambah-fungsi`: commit 084e83e (merah, 1 gagal) → ffbdf2f (hijau).
- Merge commit c768a09 di main; kedua job hijau di main setelah merge.
- ci.yml kini punya 2 job paralel: test (`npm test`, 8 test) + lint (`npm run lint`).
