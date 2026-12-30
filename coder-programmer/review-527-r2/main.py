"""Review 527 r2: dry-run PR end-to-end, issue kecil slugify spasi ganda."""
import re

def slugify_sebelum(judul):  # bug: spasi ganda -> tanda hubung ganda
    return judul.lower().replace(" ", "-")

def slugify_sesudah(judul):  # perubahan terkecil: runtuhkan whitespace
    return re.sub(r"\s+", "-", judul.strip().lower())

def main():
    kasus = "Halo  Dunia   Baru"
    sebelum, sesudah = slugify_sebelum(kasus), slugify_sesudah(kasus)
    print(f"reproduksi SEBELUM: slugify({kasus!r}) = {sebelum!r} (diharapkan 'halo-dunia-baru')")
    print(f"reproduksi SESUDAH: slugify({kasus!r}) = {sesudah!r}")
    assert sebelum == "halo--dunia---baru" and sesudah == "halo-dunia-baru"
    for judul, harap in [("Satu", "satu"), ("  A B  ", "a-b"), ("Judul Biasa", "judul-biasa")]:
        assert slugify_sesudah(judul) == harap, judul
    print("test relevan: 3/3 lulus; diff = 1 berkas, 2 baris berubah (impor re + badan fungsi), tanpa refactor")
    print("""DRAF PR
Masalah: slugify menghasilkan tanda hubung ganda untuk spasi ganda.
Cara Reproduksi: slugify('Halo  Dunia   Baru') -> 'halo--dunia---baru'.
Perubahan: runtuhkan whitespace berurutan dengan re.sub(r'\\s+', '-', ...).
Bukti Test: reproduksi sesudah -> 'halo-dunia-baru'; 3 kasus tepi lulus.""")
    print("PASS 527-r2: reproduksi sebelum/sesudah, diff kecil, draf PR 4 bagian")

if __name__ == "__main__":
    main()
