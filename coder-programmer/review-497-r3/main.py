"""497 ronde 3 — Prediksi vs bukti deploy di folder terpisah (stdlib, assert).

Skenario A/B/C dijalankan sungguhan di folder sementara terpisah memakai
program_utama.py ASLI (path relatif), lalu skenario gagal diuji ulang
dengan program_utama_perbaikan.py (path berbasis lokasi program + mkdir).
Bukti ditulis ke HASIL.md.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
APP = BASE / "app"


def jalan(script: Path, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script)], cwd=cwd,
                          capture_output=True, text=True, timeout=30)


def salin_asli(tujuan: Path, ikut_pesan: bool = True) -> Path:
    tujuan.mkdir(parents=True, exist_ok=True)
    shutil.copy(APP / "program_utama.py", tujuan / "program_utama.py")
    if ikut_pesan:
        shutil.copy(APP / "pesan.py", tujuan / "pesan.py")
    return tujuan / "program_utama.py"


def main() -> None:
    bukti = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        # --- A: hanya program_utama.py disalin ---
        a = root / "a"
        script_a = salin_asli(a, ikut_pesan=False)
        (a / "output").mkdir()
        r = jalan(script_a, cwd=a)
        assert r.returncode != 0 and "ModuleNotFoundError" in r.stderr and "pesan" in r.stderr, r.stderr
        assert not list(a.rglob("hasil.txt"))
        bukti.append(("A hanya program_utama disalin", "GAGAL ModuleNotFoundError: pesan",
                      "impor", "tidak ada"))
        # --- B: cwd berbeda, output/ ada di cwd DAN di folder program ---
        prog_b, cwd_b = root / "b" / "program", root / "b" / "cwd"
        script_b = salin_asli(prog_b)
        (prog_b / "output").mkdir(); (cwd_b / "output").mkdir(parents=True)
        r = jalan(script_b, cwd=cwd_b)
        assert r.returncode == 0, r.stderr
        assert (cwd_b / "output" / "hasil.txt").exists(), "hasil harus mendarat di cwd"
        assert not (prog_b / "output" / "hasil.txt").exists(), "bukan di folder program"
        bukti.append(("B jalan dari cwd berbeda", "SUKSES tapi salah tempat",
                      "-", "cwd/output/hasil.txt (bukan folder program)"))
        # --- C: folder output/ tidak ada, cwd = folder program ---
        c = root / "c"
        script_c = salin_asli(c)
        r = jalan(script_c, cwd=c)
        assert r.returncode != 0 and "FileNotFoundError" in r.stderr, r.stderr
        assert not list(c.rglob("hasil.txt"))
        bukti.append(("C folder output tidak ada", "GAGAL FileNotFoundError",
                      "tulis berkas", "tidak ada"))
        # --- Perbaikan: uji ulang skenario gagal B dan C ---
        prog_f, cwd_f = root / "f" / "program", root / "f" / "cwd"
        prog_f.mkdir(parents=True); cwd_f.mkdir(parents=True)
        shutil.copy(APP / "pesan.py", prog_f / "pesan.py")
        shutil.copy(APP / "program_utama_perbaikan.py", prog_f / "program_utama.py")
        # B+C sekaligus: cwd berbeda DAN output belum ada di mana pun.
        r = jalan(prog_f / "program_utama.py", cwd=cwd_f)
        assert r.returncode == 0, r.stderr
        hasil_f = prog_f / "output" / "hasil.txt"
        assert hasil_f.read_text(encoding="utf-8") == "Halo, dunia! Selamat datang.\n"
        assert not list(cwd_f.rglob("hasil.txt")), "cwd tidak boleh kotor"
        bukti.append(("B+C versi perbaikan", "SUKSES", "-", "folder program/output/hasil.txt"))
        # A versi perbaikan tetap gagal impor (memang berkasnya hilang) — jujur.
        a2 = root / "a2"; a2.mkdir()
        shutil.copy(APP / "program_utama_perbaikan.py", a2 / "program_utama.py")
        r = jalan(a2 / "program_utama.py", cwd=a2)
        assert r.returncode != 0 and "ModuleNotFoundError" in r.stderr
        bukti.append(("A versi perbaikan", "tetap GAGAL ModuleNotFoundError: pesan",
                      "impor", "tidak ada (perbaikan path tidak menambal berkas hilang)"))
    # Manifest <= 6 baris dan memuat enam hal wajib.
    manifest = (BASE / "MANIFEST.md").read_text(encoding="utf-8").strip().splitlines()
    assert len(manifest) <= 6, manifest
    gabung = "\n".join(manifest).lower()
    for kata in ["python", "pesan.py", "library eksternal: tidak ada",
                 "folder data", "izin", "perintah"]:
        assert kata in gabung, kata
    assert (BASE / "PREDIKSI.md").exists()
    baris = ["# 497 — Bukti uji folder terpisah", "",
             "| Skenario | Bukti | Tahap gagal | Lokasi hasil.txt |",
             "|---|---|---|---|"]
    baris += [f"| {s} | {b} | {t} | {l} |" for s, b, t, l in bukti]
    baris += ["", "Prediksi yang meleset: skenario B kuprediksi gagal "
              "FileNotFoundError, ternyata sukses tetapi hasil.txt mendarat di "
              "cwd/output karena path relatif diselesaikan terhadap cwd dan "
              "folder output kebetulan ada di sana — gagal diam-diam salah "
              "tempat lebih berbahaya daripada error keras."]
    (BASE / "HASIL.md").write_text("\n".join(baris) + "\n", encoding="utf-8")
    for s, b, t, l in bukti:
        print(f"{s}: {b} | tahap={t} | lokasi={l}")
    print("497 PASS")


if __name__ == "__main__":
    main()
