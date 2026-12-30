"""Lesson 600 — Automasi berkas aman: dry-run dulu, apply, idempotent.

Folder uji 10 berkas dummy ekstensi campuran dibuat program di subfolder
kerja/ (dibersihkan tiap run agar demonstrasi deterministik). Skrip
mengelompokkan berkas per ekstensi: mode dry-run hanya menampilkan
rencana, mode apply memindahkan, run ulang tidak mengubah apa pun.
"""
import shutil
from pathlib import Path

KERJA = Path(__file__).with_name("kerja")
FOLDER_UJI = KERJA / "folder-uji"
DUMMY = ["laporan.txt", "catatan.txt", "ide.txt",
         "foto1.jpg", "foto2.jpg",
         "dokumen.pdf", "skripsi.pdf",
         "data.csv", "readme.md", "logo.png"]


def buat_folder_uji():
    if KERJA.exists():
        shutil.rmtree(KERJA)  # hanya subfolder kerja milik skrip ini
    FOLDER_UJI.mkdir(parents=True)
    for nama in DUMMY:
        (FOLDER_UJI / nama).write_text(f"isi dummy {nama}\n", encoding="utf-8")


def rencana_pengelompokan(folder):
    """Daftar (sumber, tujuan) untuk berkas lepas di akar folder."""
    rencana = []
    for berkas in sorted(folder.iterdir()):
        if berkas.is_file():
            ekstensi = berkas.suffix.lstrip(".").lower() or "tanpa-ekstensi"
            rencana.append((berkas, folder / ekstensi / berkas.name))
    return rencana


def kelompokkan(folder, dry_run=True):
    rencana = rencana_pengelompokan(folder)
    for sumber, tujuan in rencana:
        print(f"{'[dry-run] akan pindah' if dry_run else 'pindah'}: "
              f"{sumber.name} -> {tujuan.parent.name}/{tujuan.name}")
        if not dry_run:
            tujuan.parent.mkdir(exist_ok=True)
            sumber.rename(tujuan)
    return rencana


if __name__ == "__main__":
    buat_folder_uji()
    awal = sorted(p.name for p in FOLDER_UJI.iterdir() if p.is_file())
    assert awal == sorted(DUMMY) and len(awal) == 10
    print(f"Folder uji: {len(awal)} berkas dummy {awal}")

    # 1) Dry-run: rencana ditampilkan, tidak ada berkas yang pindah.
    rencana = kelompokkan(FOLDER_UJI, dry_run=True)
    assert len(rencana) == 10
    sesudah_dry = sorted(p.name for p in FOLDER_UJI.iterdir() if p.is_file())
    assert sesudah_dry == awal, "dry-run tidak boleh mengubah data"
    assert not any(p.is_dir() for p in FOLDER_UJI.iterdir())
    print("Dry-run selesai: rencana 10 pindahan, 0 berkas berubah.")

    # 2) Apply: berkas sungguhan terkelompok per ekstensi.
    dipindah = kelompokkan(FOLDER_UJI, dry_run=False)
    assert len(dipindah) == 10
    assert [p for p in FOLDER_UJI.iterdir() if p.is_file()] == []
    kelompok = {d.name: sorted(f.name for f in d.iterdir())
                for d in FOLDER_UJI.iterdir() if d.is_dir()}
    print("Hasil pengelompokan:", kelompok)
    assert kelompok == {
        "txt": ["catatan.txt", "ide.txt", "laporan.txt"],
        "jpg": ["foto1.jpg", "foto2.jpg"],
        "pdf": ["dokumen.pdf", "skripsi.pdf"],
        "csv": ["data.csv"], "md": ["readme.md"], "png": ["logo.png"],
    }

    # 3) Idempotent: menjalankan ulang tidak memindahkan apa pun.
    rencana_ulang = kelompokkan(FOLDER_UJI, dry_run=False)
    assert rencana_ulang == []
    print("Run ulang: 0 pindahan (idempotent).")
    print("PASS lesson 600: dry-run aman, apply terkelompok, run ulang idempotent.")
