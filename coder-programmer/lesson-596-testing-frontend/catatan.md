# Lesson 596 — Testing Frontend: Menguji Perilaku Pengguna

Track: Web Frontend. Latihan: komponen formulir + dua test (error muncul
saat email kosong; tombol kirim aktif saat isian valid), elemen dicari
hanya dengan getByRole / getByLabelText.

## Substitusi jujur

Aslinya React Testing Library. Di sini komponen formulir dan DOM mini
disimulasikan dalam Python stdlib (`main.py`): `render()` menghasilkan
daftar elemen ber-role/nama/label, dan helper `get_by_role` /
`get_by_label_text` meniru semantik Testing Library (gagal bila hasil
bukan tepat satu). Disiplinnya identik: test tidak pernah menyentuh class
CSS, urutan div, atau variabel state internal.

## Yang dikerjakan

`FormulirDaftar`: kolom Email (role textbox, label "Email"), tombol
"Kirim" (role button) nonaktif sampai email valid, pesan error role
alert. Test 1: klik kirim dengan email kosong → alert "Email wajib
diisi" muncul dan tombol memang nonaktif. Test 2: ketik email valid →
tombol aktif, klik → tidak ada alert. Semua pencarian lewat role+nama
atau label; assert nyata di tiap langkah. `python3 main.py` → PASS.

## Kuis

"Cara mencari tombol yang paling tahan terhadap perubahan implementasi
adalah..." Pilihan: 0 class CSS, 1 urutan div di DOM, 2 role dan nama
yang terlihat pengguna, 3 nama variabel state.

**Jawaban: indeks 2 — role dan nama yang terlihat pengguna.** Itulah yang
dilihat/didengar pengguna (termasuk lewat screen reader); class, struktur
div, dan nama state bisa berubah saat refactor tanpa mengubah perilaku,
dan test berbasis hal-hal itu akan pecah sia-sia.
