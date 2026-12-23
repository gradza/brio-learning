"""498 — Profiling pencarian duplikat email: O(n^2) vs Set O(n).

Normalisasi: strip + lower. Mengembalikan duplikat PERTAMA menurut urutan
kemunculan kedua (scanning kiri->kanan), atau None.
Prediksi tertulis ada di PREDIKSI.md; main.py mengukur dan membandingkannya.
Stdlib-only, assert.
"""
import cProfile
import io
import pstats
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
N = 5000


def normalize(email: str) -> str:
    return email.strip().lower()


def find_dup_naive(emails):
    """O(n^2) worst case, O(1) memori tambahan, early exit saat ketemu."""
    norm = [normalize(e) for e in emails]
    for j in range(len(norm)):
        for i in range(j):
            if norm[i] == norm[j]:
                return norm[j]
    return None


def find_dup_set(emails):
    """O(n) rata-rata, O(n) memori untuk set yang sudah dilihat."""
    seen = set()
    for e in emails:
        key = normalize(e)
        if key in seen:
            return key
        seen.add(key)
    return None


def scenario(kind: str):
    emails = [f"user{i}@example.com" for i in range(N)]
    if kind == "posisi-2":
        emails[1] = emails[0]          # duplikat di posisi ke-2
    elif kind == "terakhir":
        emails[-1] = emails[0]         # duplikat baru ketemu di akhir
    elif kind == "tidak-ada":
        pass
    else:
        raise ValueError(kind)
    return emails


def timed(fn, emails, repeats=1):
    best = float("inf")
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = fn(emails)
        best = min(best, time.perf_counter() - start)
    return result, best


def correctness_tests() -> None:
    for fn in (find_dup_naive, find_dup_set):
        assert fn([]) is None                                  # kosong
        assert fn(["[EMAIL-REDACTED]"]) is None                         # tunggal
        assert fn([" [EMAIL-REDACTED] ", "[EMAIL-REDACTED]"]) == "[EMAIL-REDACTED]"       # kapital + spasi
        assert fn(["[EMAIL-REDACTED]", "[EMAIL-REDACTED]", "[EMAIL-REDACTED]"]) is None   # tanpa duplikat
        # Urutan duplikat pertama: b berulang di indeks 2, a baru di indeks 3.
        assert fn(["[EMAIL-REDACTED]", "[EMAIL-REDACTED]", " [EMAIL-REDACTED]", "[EMAIL-REDACTED]"]) == "[EMAIL-REDACTED]"
        # Duplikat paling awal yang mungkin.
        assert fn(["[EMAIL-REDACTED]", "[EMAIL-REDACTED]", "[EMAIL-REDACTED]"]) == "[EMAIL-REDACTED]"
    print("[ok] test: kosong, tunggal, kapital/spasi, tanpa duplikat, urutan duplikat pertama")


def main() -> None:
    assert "Prediksi" in (BASE / "PREDIKSI.md").read_text(encoding="utf-8")
    correctness_tests()

    print(f"\n{'skenario':<12} {'naive O(n^2)':>14} {'set O(n)':>12}  hasil")
    timings = {}
    for kind in ("posisi-2", "terakhir", "tidak-ada"):
        emails = scenario(kind)
        r_naive, t_naive = timed(find_dup_naive, emails)
        r_set, t_set = timed(find_dup_set, emails, repeats=20)
        assert r_naive == r_set, (kind, r_naive, r_set)
        timings[kind] = (t_naive, t_set)
        print(f"{kind:<12} {t_naive*1000:>11.2f} ms {t_set*1000:>9.3f} ms  {r_naive!r}")

    # Early exit vs worst case (longgar, anti-flaky: beda orde magnitudo).
    assert timings["posisi-2"][0] < timings["terakhir"][0] / 50, timings
    assert timings["tidak-ada"][0] > timings["terakhir"][0] / 3, timings
    # Set menang telak di worst case.
    assert timings["terakhir"][1] < timings["terakhir"][0] / 10, timings
    assert timings["tidak-ada"][1] < timings["tidak-ada"][0] / 10, timings
    print("[ok] early exit (posisi-2) jauh lebih cepat; worst case naive ~12,5 jt perbandingan; Set menang di worst case")

    # Profil cProfile untuk skenario worst case (bukti fungsi panasnya).
    emails = scenario("tidak-ada")
    profiler = cProfile.Profile()
    profiler.enable()
    assert find_dup_naive(emails) is None
    profiler.disable()
    stats = pstats.Stats(profiler, stream=io.StringIO())
    stats.sort_stats("cumulative")
    top = stats.stats  # dict func -> (cc, nc, tt, ct, callers)
    hot = max(top.items(), key=lambda kv: kv[1][3])
    assert "find_dup_naive" in hot[0][2], hot
    print(f"[ok] cProfile worst case: fungsi terpanas {hot[0][2]} "
          f"cumulative={hot[1][3]*1000:.1f} ms")

    # Trade-off memori: set menyimpan n string ternormalisasi; naive O(1) ekstra
    # (di luar list normalisasi yang sama-sama dibuat versi naive di sini).
    seen = {normalize(e) for e in scenario("tidak-ada")}
    approx = sys.getsizeof(seen) + sum(sys.getsizeof(s) for s in seen)
    assert len(seen) == N and approx > 100_000
    print(f"[ok] trade-off memori: Set menyimpan {len(seen)} entri "
          f"(~{approx/1024:.0f} KiB string+tabel) demi waktu O(n); "
          f"naive O(1) memori tambahan tapi O(n^2) waktu worst case")

    print("PASS 498 profiling duplikat O(n^2) vs Set O(n)")


if __name__ == "__main__":
    main()
