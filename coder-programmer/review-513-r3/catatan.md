# Review 513 r3 — VM mini (reviewId 400)

## Latihan (`main.py`, stdlib, assert PASS)

- `jalankan(instruksi)` — VM stack dengan `PUSH/ADD/SUB/MUL/PRINT` plus `STORE/LOAD`
  (dict variabel); stack dicetak sesudah tiap instruksi.
- Program 1: `(7+5)*3` → `PRINT` 36, stack akhir `[36]`.
- Program 2: `(10-4)*(2+3)` — hasil kurang (6) di-`STORE kurang`, lalu `LOAD kurang`
  dikali hasil tambah (5) → 30.
- Error jelas, bukan crash mentah: `ADD` dengan stack < 2, instruksi tak dikenal,
  `LOAD` variabel yang belum di-`STORE`, dan `PRINT` stack kosong semuanya melempar
  `VMError` berpesan (di-assert isi pesannya; exception lain = gagal).

## Refleksi: compiler vs interpreter/runtime vs CPU

Compiler menerjemahkan seluruh program sumber menjadi bentuk lain (kode mesin atau
bytecode) sebelum program berjalan, jadi kesalahan bentuk ketahuan lebih awal dan hasil
terjemahannya bisa dijalankan berulang tanpa menerjemahkan lagi. Interpreter/runtime
seperti VM mini ini mengeksekusi instruksi satu per satu saat program berjalan: ia yang
memegang stack, variabel, dan memutuskan arti tiap instruksi, sehingga lebih portabel dan
fleksibel tetapi membayar biaya penafsiran di setiap langkah. CPU sungguhan melakukan hal
yang mirip di level perangkat keras — mengambil instruksi, men-decode, mengeksekusi —
tetapi instruksinya tetap dan sangat sederhana, dan ia tidak tahu apa-apa soal variabel
atau pesan error yang ramah. VM perangkat lunak pada dasarnya meniru CPU di atas CPU:
instruksinya (bytecode) dirancang untuk kenyamanan bahasa, bukan untuk silikon. Karena
itu batas compiler/interpreter/CPU sebenarnya soal *kapan* dan *di lapisan mana*
penerjemahan terjadi, bukan soal siapa yang "menjalankan" program sendirian.

## Kuis

Soal: apa itu JIT (just-in-time compilation)?

**Jawaban benar: opsi indeks 2** — runtime memantau kode yang sering dieksekusi
(*hot code*), lalu mengompilasi bagian panas itu ke kode native mesin saat program
berjalan, sehingga loop yang panas berjalan secepat kode terkompilasi sementara kode
yang jarang disentuh tetap ditafsirkan murah. Bukan kompilasi seluruh program di awal
(itu AOT/compiler biasa) dan bukan sekadar menafsirkan baris demi baris tanpa kompilasi
(itu interpreter murni).
