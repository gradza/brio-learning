"""498 ronde 3 — Audit kuadrat tersembunyi duplikat(emails) (stdlib, assert).

Semantik PERSIS fungsi latihan: normalisasi strip().lower() dulu, kembalikan
email ternormalisasi yang muncul lebih dari sekali, masing-masing sekali,
urutan menurut kemunculan KEDUA. Jadi ' [EMAIL-REDACTED] ' dan '[EMAIL-REDACTED]' duplikat.
Versi lama: list seen/hasil, cek `in` list = O(n) per elemen -> O(n^2).
Versi baru: set seen/sudah, cek `in` set = O(1) rata-rata -> O(n) rata-rata.
"""
import cProfile
import io
import pstats
import random
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent


def duplikat_lama(emails):
    seen, hasil = [], []
    for email in emails:
        e = email.strip().lower()
        if e in seen:                 # pindai list: O(len(seen))
            if e not in hasil:        # pindai list lagi
                hasil.append(e)
        else:
            seen.append(e)
    return hasil


def duplikat_baru(emails):
    seen, sudah, hasil = set(), set(), []
    for email in emails:
        e = email.strip().lower()    # normalisasi sekali per email
        if e in seen:                 # hash lookup: O(1) rata-rata
            if e not in sudah:
                sudah.add(e)
                hasil.append(e)       # urutan kemunculan kedua terjaga
        else:
            seen.add(e)
    return hasil


def ukur(fn, data, ulang=1):
    terbaik = float("inf")
    for _ in range(ulang):
        t0 = time.perf_counter()
        fn(data)
        terbaik = min(terbaik, time.perf_counter() - t0)
    return terbaik


def main() -> None:
    n = 6000
    pola = {
        "unik": [f"user{i}@x.com" for i in range(n)],
        "sama berulang sejak awal": ["[EMAIL-REDACTED]"] * n,
        "duplikat di akhir": [f"user{i}@x.com" for i in range(n - 1)] + ["[EMAIL-REDACTED]"],
    }
    baris = ["# 498 — Hasil ukur duplikat(emails)", "",
             "| Pola (n=6000) | lama (ms) | baru (ms) | hasil |",
             "|---|---|---|---|"]
    waktu = {}
    for nama, data in pola.items():
        hasil_lama, hasil_baru = duplikat_lama(data), duplikat_baru(data)
        assert hasil_lama == hasil_baru, nama
        t_lama = ukur(duplikat_lama, data)
        t_baru = ukur(duplikat_baru, data, ulang=20)
        waktu[nama] = (t_lama, t_baru)
        baris.append(f"| {nama} | {t_lama*1000:.1f} | {t_baru*1000:.2f} | {hasil_baru} |")
        print(f"{nama}: lama={t_lama*1000:.1f}ms baru={t_baru*1000:.2f}ms hasil={hasil_baru}")
    # Bottleneck hanya meledak saat seen besar: unik & duplikat-di-akhir.
    assert waktu["unik"][0] > 20 * waktu["unik"][1]
    assert waktu["duplikat di akhir"][0] > 20 * waktu["duplikat di akhir"][1]
    assert waktu["sama berulang sejak awal"][0] < waktu["unik"][0] / 10, \
        "seen ukuran 1 -> versi lama pun cepat; kuadratnya tersembunyi"
    # cProfile versi lama pola unik: waktu habis di duplikat_lama sendiri.
    pr = cProfile.Profile(); pr.enable(); duplikat_lama(pola["unik"]); pr.disable()
    buf = io.StringIO(); pstats.Stats(pr, stream=buf).sort_stats("cumulative").print_stats(3)
    profil = buf.getvalue()
    assert "duplikat_lama" in profil
    # Oracle: versi lama sebagai kebenaran, 300 daftar acak seed 42.
    rng = random.Random(42)
    pool = ["[EMAIL-REDACTED]", " [EMAIL-REDACTED] ", "[EMAIL-REDACTED]", "[EMAIL-REDACTED] ", "[EMAIL-REDACTED]",
            "[EMAIL-REDACTED]", "[EMAIL-REDACTED]", " [EMAIL-REDACTED]", "", " ", "[EMAIL-REDACTED]"]
    for i in range(300):
        data = [rng.choice(pool) for _ in range(rng.randint(0, 30))]
        assert duplikat_baru(data) == duplikat_lama(data), (i, data)
    print("oracle 300 daftar seed=42: persis sama (isi + urutan)")
    # Tepi.
    assert duplikat_baru([]) == duplikat_lama([]) == []
    assert duplikat_baru(["[EMAIL-REDACTED]"] * 5) == ["[EMAIL-REDACTED]"]
    assert duplikat_baru(["[EMAIL-REDACTED]", "[EMAIL-REDACTED]"]) == []
    assert duplikat_baru([" [EMAIL-REDACTED] ", "[EMAIL-REDACTED]"]) == ["[EMAIL-REDACTED]"], "spasi/kapital ternormalisasi = duplikat"
    assert duplikat_baru(["[EMAIL-REDACTED]", "[EMAIL-REDACTED]", "[EMAIL-REDACTED]", "[EMAIL-REDACTED]"]) == ["[EMAIL-REDACTED]", "[EMAIL-REDACTED]"], \
        "urutan kemunculan kedua, bukan pertama"
    # Versi baru 60.000 unik: tetap cepat (linear).
    besar = [f"user{i}@x.com" for i in range(60000)]
    t_besar = ukur(duplikat_baru, besar, ulang=5)
    assert duplikat_baru(besar) == []
    assert t_besar < waktu["unik"][0], "60rb baru harus mengalahkan 6rb lama"
    print(f"baru 60000 unik: {t_besar*1000:.1f}ms (lama 6000 unik: {waktu['unik'][0]*1000:.1f}ms)")
    baris += ["", f"Baru 60.000 unik: {t_besar*1000:.1f} ms — lebih cepat dari lama 6.000 unik.",
              "Oracle 300 daftar acak (seed 42, panjang 0-30, pool variasi kapital/spasi): "
              "persis sama isi + urutan dengan versi lama.",
              "", "## Penjelasan",
              "Bottleneck: `e in seen` pada list memindai dari awal; pola unik memaksa "
              "0+1+...+5999 ~ 18 juta perbandingan string, dan duplikat-di-akhir sama "
              "parahnya karena duplikat baru ketemu setelah seen penuh — sedangkan pola "
              "sama-berulang seen-nya cuma 1 elemen sehingga kuadratnya tersembunyi dan "
              "uji kecil/seragam tidak akan menangkapnya.",
              "Kompleksitas: lama O(n^2) waktu worst-case, baru O(n) rata-rata "
              "(hash set O(1) rata-rata per lookup; worst-case hash collision tetap bisa "
              "lebih buruk, tapi bukan pola realistis untuk email).",
              "Memori: lama O(n) untuk list seen + O(d) hasil; baru O(n) set seen + "
              "O(d) set sudah + O(d) hasil — konstanta lebih besar (hash table), "
              "ditukar dengan waktu linear; urutan hasil dijaga list hasil, bukan set."]
    (BASE / "HASIL.md").write_text("\n".join(baris) + "\n", encoding="utf-8")
    print("498 PASS")


if __name__ == "__main__":
    main()
