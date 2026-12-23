# 462 Token LLM (review ronde 2).
# PENGGANTI JUJUR: tidak ada tokenizer/LLM eksternal yang dipanggil.
# Tokenizer sederhana buatan sendiri (greedy longest-match atas kosakata
# potongan kata) dipakai sebagai PADANAN ilustratif; angka tokennya bukan
# angka tokenizer model sungguhan, tetapi fenomenanya sama.
KOSAKATA = ["mempertanggungjawabkan", "tanggung", "cerdas", "jawab", "lari",
            "ber", "mem", "per", "kan", "ke", "an", "-", "0", "1", "2", "3",
            "4", "5", "6", "7", "8", "9"]
# "mempertanggungjawabkan" sengaja TIDAK dipakai utuh di bawah (lihat catatan).

def tokenisasi(teks):
    # Greedy longest-match, tetapi kata utuh panjang dikecualikan agar
    # pemecahan subkata terlihat seperti tokenizer subword sungguhan.
    vocab = [v for v in KOSAKATA if len(v) <= 8]
    hasil, i = [], 0
    while i < len(teks):
        cocok = [v for v in vocab if teks.startswith(v, i)]
        if cocok:
            tok = max(cocok, key=len)
        else:
            tok = teks[i]  # fallback satu karakter
        hasil.append(tok); i += len(tok)
    return hasil

# Prediksi SEBELUM tokenisasi (perkiraan jumlah token)
prediksi = {"kecerdasan": 1, "mempertanggungjawabkan": 2, "berlari-lari": 2,
            "2026": 1, "847": 1}
print(f"{'teks':26} {'prediksi':>8} {'padanan':>8}  token")
aktual = {}
for teks, pred in prediksi.items():
    tok = tokenisasi(teks)
    aktual[teks] = tok
    print(f"{teks:26} {pred:>8} {len(tok):>8}  {'|'.join(tok)}")
assert aktual["kecerdasan"] == ["ke", "cerdas", "an"]
assert aktual["mempertanggungjawabkan"] == ["mem", "per", "tanggung", "jawab", "kan"]
assert aktual["berlari-lari"] == ["ber", "lari", "-", "lari"]
assert aktual["2026"] == ["2", "0", "2", "6"] and aktual["847"] == ["8", "4", "7"]
for teks, tok in aktual.items():
    assert "".join(tok) == teks  # tokenisasi lossless sebagai teks

# Tugas tingkat huruf: model melihat token, bukan huruf.
for kata in ("kecerdasan", "mempertanggungjawabkan", "berlari-lari"):
    print(f"huruf 'a' di {kata}: {kata.count('a')} "
          f"(token: {'|'.join(aktual[kata])} -> 'a' tersebar di dalam token)")
assert "kecerdasan".count("a") == 2
assert "mempertanggungjawabkan".count("a") == 4
assert "berlari-lari".count("a") == 2
balik_huruf = "kecerdasan"[::-1]
balik_token = "".join(reversed(aktual["kecerdasan"]))
print(f"balik huruf kecerdasan = {balik_huruf}; balik urutan token = {balik_token}")
assert balik_huruf == "nasadrecek" and balik_token == "ancerdaske" and balik_huruf != balik_token

# Aritmetika: langsung vs diuraikan eksplisit per digit dengan simpanan.
langsung = 847 + 596
uraian = []
simpanan, hasil_digit = 0, []
for a, b in zip(reversed("847"), reversed("596")):
    jumlah = int(a) + int(b) + simpanan
    uraian.append(f"{a}+{b}+simpanan{simpanan}={jumlah} tulis {jumlah % 10} simpan {jumlah // 10}")
    hasil_digit.append(str(jumlah % 10)); simpanan = jumlah // 10
if simpanan:
    hasil_digit.append(str(simpanan))
diuraikan = int("".join(reversed(hasil_digit)))
for u in uraian:
    print(u)
print(f"847+596 langsung={langsung}, diuraikan per digit={diuraikan} "
      f"(800+500=1300, 40+90=130, 7+6=13 -> 1443)")
assert langsung == diuraikan == 1443
print("Analisis: token != huruf/digit. Kata panjang dipecah subkata, angka "
      "dipecah per digit pada padanan ini, sehingga menghitung huruf atau "
      "membalik kata menuntut model merekonstruksi isi token, sedangkan "
      "aritmetika terbantu bila digit terpisah dan langkah simpanan ditulis "
      "eksplisit (chain-of-thought) alih-alih jawaban langsung.")
print("OK 462 r2 prediksi vs padanan token, huruf-a, balik kata, 847+596=1443 terurai")
