# 464 Feed skenario nyata (review ronde 3): hybrid fan-out, cursor snapshot, viral mendadak.
# Latensi p95 adalah MODEL simulasi deterministik, bukan ukur wall-clock.
import math, random

IKUT_BIASA, IKUT_SELEB = 200, 15
AMBANG_SELEB = 50_000          # pengikut: di atas ini fan-out-on-read
RASIO_BACA_TULIS_AMBANG = 100  # baca per tulisan: di atas ini prakomputasi menguntungkan
print("Tabel keputusan strategi feed:")
print(f"{'kelas akun':<16} {'strategi':<34} ambang keputusan")
for kelas, strategi, ambang in [
    ("biasa", "fan-out-on-write ke pengikut aktif",
     f"pengikut<{AMBANG_SELEB}, rasio baca/tulis>{RASIO_BACA_TULIS_AMBANG}"),
    ("selebritas", "fan-out-on-read: gabung saat baca",
     f"pengikut>={AMBANG_SELEB} (tulis sekali, baca digabung)"),
    ("tak aktif >30 hari", "lewati prakomputasi, bangun malas saat login",
     "40% pengikut tak aktif; hemat tulis, bayar sekali saat kembali"),
]:
    print(f"{kelas:<16} {strategi:<34} {ambang}")
assert IKUT_BIASA + IKUT_SELEB == 215

# Penulisan satu postingan akun 800 pengikut, 40% tak aktif.
pengikut, tak_aktif = 800, round(0.40 * 800)
aktif = pengikut - tak_aktif
print(f"postingan akun 800 pengikut: fan-out semua={pengikut} tulis, "
      f"aktif saja={aktif} tulis, hemat={tak_aktif} ({100*tak_aktif/pengikut:.0f}%)")
assert (pengikut, aktif, tak_aktif) == (800, 480, 320)
seleb_pengikut = 2_000_000
print(f"selebritas {seleb_pengikut} pengikut: fan-out-on-write={seleb_pengikut} tulis/postingan "
      f"vs fan-out-on-read=1 tulis + gabung {IKUT_SELEB} timeline saat baca")

# --- Pseudocode yang dijalankan sebagai kode ---
# store: sumber kebenaran postingan (edit/hapus); timeline prakomputasi boleh basi.
store = {}
def buat_post(pid, penulis, umur_jam, kedekatan, interaksi, teks="isi"):
    store[pid] = {"penulis": penulis, "umur": umur_jam, "kedekatan": kedekatan,
                  "interaksi": interaksi, "teks": teks, "dihapus": False, "versi": 1}

rng = random.Random(464)
prakomputasi = []   # id postingan dari 200 akun biasa, sudah terfan-out
for i in range(60):
    buat_post(f"b{i}", f"biasa{i % 200}", rng.uniform(0, 48), rng.random(), rng.random())
    prakomputasi.append(f"b{i}")
timeline_seleb = {}  # 15 selebritas, digabung saat baca
for s_ in range(IKUT_SELEB):
    ids = []
    for j in range(4):
        pid = f"s{s_}-{j}"
        buat_post(pid, f"seleb{s_}", rng.uniform(0, 48), rng.random(), rng.random())
        ids.append(pid)
    timeline_seleb[f"seleb{s_}"] = ids
prakomputasi += ["s0-0", "s1-1"]  # duplikat: seleb pernah terfan-out sebelum viral

def skor(p):
    kebaruan = math.exp(-p["umur"] / 12.0)
    return 0.5 * kebaruan + 0.3 * p["kedekatan"] + 0.2 * p["interaksi"]

def peringkat():
    kandidat = {}
    for pid in prakomputasi + [p for ids in timeline_seleb.values() for p in ids]:
        p = store[pid]
        if p["dihapus"]:
            continue  # lazy cleanup: saring tombstone saat baca
        kandidat[pid] = skor(p)  # dedup: id sama menimpa, satu entri
    return sorted(kandidat, key=lambda pid: (-kandidat[pid], pid))

# Cursor snapshot: halaman berikut dari daftar beku, kebal perubahan skor.
snapshots = {}
def ambil_halaman(cursor=None, ukuran=20):
    if cursor is None:
        urutan = peringkat()
        sid = f"snap{len(snapshots)}"
        snapshots[sid] = urutan
        offset = 0
    else:
        sid, offset = cursor.rsplit(":", 1)
        urutan, offset = snapshots[sid], int(offset)
    halaman = urutan[offset:offset + ukuran]
    berikut = f"{sid}:{offset + ukuran}" if offset + ukuran < len(urutan) else None
    return halaman, berikut

hal1, cursor = ambil_halaman()
assert len(hal1) == 20 and len(set(hal1)) == 20
# Skor berubah + postingan baru masuk di antara halaman 1 dan 2.
for p in store.values():
    p["interaksi"] = rng.random()
buat_post("baru-viral", "biasa1", 0.1, 1.0, 1.0)
prakomputasi.append("baru-viral")
hal2, _ = ambil_halaman(cursor)
assert len(hal2) == 20 and not set(hal1) & set(hal2)          # tanpa duplikat
assert hal1 + hal2 == snapshots[cursor.rsplit(":", 1)[0]][:40]  # tanpa hilang dari snapshot
print(f"cursor snapshot: hal1={hal1[:3]}... hal2={hal2[:3]}... irisan=0, gabungan=40 teratas snapshot")

# Edit + hapus: timeline basi disaring/diperbarui saat baca.
korban = peringkat()[0]
store[korban]["dihapus"] = True
diedit = peringkat()[0]
store[diedit]["teks"] = "isi hasil edit"
store[diedit]["versi"] += 1
sesudah = peringkat()
assert korban not in sesudah
assert store[diedit]["teks"] == "isi hasil edit" and store[diedit]["versi"] == 2
print(f"hapus {korban}: hilang dari feed walau masih di timeline; edit {diedit}: versi 2 terbaca")

# Akun tiba-tiba viral melewati ambang: strategi beralih write -> read.
akun = {"pengikut": 800, "strategi": "fan-out-on-write"}
akun["pengikut"] = 120_000
assert akun["pengikut"] >= AMBANG_SELEB
akun["strategi"] = "fan-out-on-read"
postingan_lama = 100
# Backfill: salin 100 postingan lama ke timeline seleb (100 tulis sekali),
# pengikut baru langsung melihat riwayat; dedup mencegah ganda bagi pengikut lama.
# Lazy: 0 tulis, tetapi pengikut baru kehilangan riwayat lama sampai ada pemicu.
print(f"viral 800->{akun['pengikut']} pengikut: strategi={akun['strategi']}; "
      f"backfill={postingan_lama} tulis sekali vs lazy=0 tulis tetapi riwayat hilang bagi pengikut baru")
for j in range(3):
    buat_post(f"viral-{j}", "akun-viral", j + 1, 0.9, 0.9)
timeline_seleb["akun-viral"] = [f"viral-{j}" for j in range(3)]
prakomputasi.append("viral-0")  # sisa fan-out lama sebelum beralih
hasil = peringkat()
assert hasil.count("viral-0") == 1  # dedup menelan tumpang tindih backfill/prakomputasi

# Model latensi baca feed: gabung prakomputasi + 15 seleb, target p95<200 ms.
latensi = sorted(2 + sum(rng.uniform(1, 6) for _ in range(IKUT_SELEB)) + rng.uniform(1, 10)
                 for _ in range(1000))
p95 = latensi[int(0.95 * len(latensi))]
print(f"model latensi baca feed: p95={p95:.1f} ms (target <200 ms), maks={latensi[-1]:.1f} ms")
assert p95 < 200
print("Trade-off: prakomputasi memindahkan biaya ke tulis (cepat dibaca, boros "
      "untuk selebritas/tak aktif); fan-out-on-read hemat tulis tetapi baca lebih "
      "berat. Hybrid + cursor snapshot + tombstone menjaga p95 dan konsistensi halaman.")
print(f"OK 464 r3 ikuti 200+15 tulis 800->{aktif} aktif saja p95 model={p95:.1f} ms cursor snapshot stabil")
