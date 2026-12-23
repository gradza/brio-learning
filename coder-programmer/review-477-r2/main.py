"""477 r2: drift model churn v2.1 - dataset sintetis 200 baris x2, ambang
ditetapkan SEBELUM hasil, shadow scoring, keputusan berbasis angka."""
import pathlib, random, statistics
HERE = pathlib.Path(__file__).parent
AMBANG_UBAH_PCT = 20.0      # ditetapkan sebelum melihat hasil
AMBANG_MISSING_PP = 5.0
rng = random.Random(42)
def buat(n, rata_transaksi, missing_keluhan):
    baris = []
    for _ in range(n):
        baris.append({
            "usia_akun_hari": max(1, rng.gauss(400, 120)),
            "jumlah_transaksi_7hari": max(0, rng.gauss(rata_transaksi, 3)),
            "jumlah_keluhan": None if rng.random() < missing_keluhan else rng.randint(0, 3),
            "kanal": rng.choice(["app", "web", "app", "app"]),
        })
    return baris
minggu1 = buat(200, 12, 0.02)          # kondisi normal saat latih
minggu2 = buat(200, 12 * 0.6, 0.02)    # transaksi turun 40%, fitur lain stabil
def ringkas(data, fitur):
    nilai = [b[fitur] for b in data if b[fitur] is not None]
    missing = 100 * (len(data) - len(nilai)) / len(data)
    return statistics.mean(nilai), missing
hasil = {}
for fitur in ("usia_akun_hari", "jumlah_transaksi_7hari", "jumlah_keluhan"):
    m1, miss1 = ringkas(minggu1, fitur)
    m2, miss2 = ringkas(minggu2, fitur)
    ubah = 100 * (m2 - m1) / m1
    drift = abs(ubah) > AMBANG_UBAH_PCT or (miss2 - miss1) > AMBANG_MISSING_PP
    hasil[fitur] = (m1, m2, ubah, miss1, miss2, drift)
    print(f"{fitur}: rata-rata {m1:.2f} -> {m2:.2f} ({ubah:+.1f}%), "
          f"missing {miss1:.1f}% -> {miss2:.1f}%, drift={'YA' if drift else 'tidak'}")
prop_app = [sum(1 for b in d if b["kanal"] == "app") / len(d) for d in (minggu1, minggu2)]
print(f"kanal app: {prop_app[0]:.2f} -> {prop_app[1]:.2f} (stabil)")
assert hasil["jumlah_transaksi_7hari"][5] is True        # drift terdeteksi
assert hasil["usia_akun_hari"][5] is False               # fitur stabil tidak alarm
assert abs(prop_app[1] - prop_app[0]) < 0.15
# Shadow: aturan skor sama di kedua minggu; label churn asli belum ada -> akurasi
# TIDAK bisa dihitung, hanya tingkat prediksi positif yang bisa dibandingkan.
def prediksi_positif(data):
    return sum(1 for b in data if b["jumlah_transaksi_7hari"] < 6) / len(data)
p1, p2 = prediksi_positif(minggu1), prediksi_positif(minggu2)
print(f"shadow prediksi churn positif: {p1:.1%} -> {p2:.1%} (akurasi belum bisa: label belum tersedia)")
assert p2 > p1 + 0.10
keputusan = (
    "Keputusan: TAHAN rilis model baru dan jangan rollback membabi buta; v2.1 tetap "
    "jalan dengan pemantauan ketat. Bukti: jumlah_transaksi_7hari turun "
    f"{abs(hasil['jumlah_transaksi_7hari'][2]):.0f}% melewati ambang {AMBANG_UBAH_PCT:.0f}%, "
    "sedangkan usia akun, keluhan, dan proporsi kanal stabil serta missing tidak naik, "
    "pola yang lebih cocok dengan perubahan perilaku pengguna asli daripada bug pipeline "
    "(bug biasanya menaikkan missing/nilai nol massal di banyak fitur). Shadow menunjukkan "
    f"prediksi positif naik {p1:.0%}->{p2:.0%}, tetapi akurasi belum dapat dinilai tanpa label. "
    "Latih ulang memakai data berlabel terbaru (versi data dicatat di registry), evaluasi "
    "offline melawan v2.1, lalu canary 10% pengguna; batalkan bila prediksi positif menyimpang "
    "jauh dari shadow atau keluhan pengguna naik.")
(HERE / "keputusan-drift.md").write_text("# Drift churn v2.1\n\n" + keputusan + "\n")
print(keputusan)
print("477 r2 OK")
