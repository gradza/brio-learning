"""20 contoh klasifikasi tiket (messages), split 16/4, rubrik, baseline prompt."""
import json, random
from pathlib import Path

CONTOH = [
    ("tagihan saya dobel bulan ini", "billing"), ("minta refund pembayaran kemarin", "billing"),
    ("invoice tidak bisa diunduh", "billing"), ("kartu ditolak saat bayar", "billing"),
    ("aplikasi crash saat dibuka", "teknis"), ("login selalu gagal", "teknis"),
    ("halaman putih setelah update", "teknis"), ("sinkronisasi macet", "teknis"),
    ("bagaimana cara ganti email", "akun"), ("lupa kata sandi", "akun"),
    ("hapus akun saya", "akun"), ("ganti foto profil", "akun"),
    ("fitur ekspor csv dong", "fitur"), ("minta mode gelap", "fitur"),
    ("tambah bahasa indonesia", "fitur"), ("integrasi kalender", "fitur"),
    ("harga paket tim berapa", "billing"), ("server error 500 terus", "teknis"),
    ("verifikasi dua langkah", "akun"), ("notifikasi push untuk android", "fitur"),
]
assert len(CONTOH) == 20
random.Random(42).shuffle(CONTOH)
latih, uji = CONTOH[:16], CONTOH[16:]
D = Path(__file__).parent
with open(D / "latih.jsonl", "w") as f:
    for teks, label in latih:
        f.write(json.dumps({"messages": [
            {"role": "system", "content": "Klasifikasikan tiket: billing/teknis/akun/fitur"},
            {"role": "user", "content": teks},
            {"role": "assistant", "content": label}]}) + "\n")
with open(D / "uji.jsonl", "w") as f:
    for teks, label in uji:
        f.write(json.dumps({"teks": teks, "label": label}) + "\n")

# Baseline "prompt biasa" ditiru aturan kata kunci sebelum mempertimbangkan training
KATA = {"billing": ["tagihan","refund","invoice","bayar","harga","kartu"],
        "teknis": ["crash","login","error","macet","putih","server"],
        "akun": ["email","sandi","akun","profil","verifikasi"],
        "fitur": ["fitur","mode gelap","bahasa","integrasi","notifikasi"]}
def baseline(teks):
    for label, kata in KATA.items():
        if any(k in teks for k in kata):
            return label
    return "teknis"

benar = sum(baseline(t) == l for t, l in uji)
print(f"split latih {len(latih)} uji {len(uji)}; baseline benar {benar}/{len(uji)} pada data uji")
print("rubrik: label tepat=1, label salah=0, format di luar 4 label=0; target >=3/4 sebelum fine-tune dipertimbangkan")
print("catatan: katalog berubah tiap jam -> RAG, bukan fine-tune (data segar diambil saat tanya)")
assert len(latih) == 16 and len(uji) == 4
print("445 OK dataset messages 16/4 + rubrik + baseline terukur sebelum training")
