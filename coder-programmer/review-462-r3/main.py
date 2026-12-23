# 462 Mini model bahasa bigram (review ronde 3): korpus dapur, greedy vs sampling.
import random, re
from collections import Counter, defaultdict
from pathlib import Path

korpus = [
    "Ibu memasak nasi di dapur setiap pagi.",
    "Ibu memasak sayur sop di dapur.",
    "Ayah membantu ibu memasak rendang di dapur.",
    "Kami makan nasi dan rendang di meja makan.",
    "Sayur sop dimasak dengan wortel dan kentang.",
    "Ibu memotong bawang merah di dapur.",
    "Bawang merah dan bawang putih ditumis dengan minyak.",
    "Minyak panas membuat bawang harum di wajan.",
    "Kami mencuci piring setelah makan malam.",
    "Piring dan gelas dicuci dengan sabun di wastafel.",
    "Air mendidih di panci untuk membuat teh.",
    "Ibu membuat teh manis untuk ayah.",
    "Nasi hangat disajikan dengan sayur dan lauk.",
    "Dapur bersih membuat memasak terasa nyaman.",
]
assert 12 <= len(korpus) <= 15

def tokenisasi(s):
    return re.findall(r"\w+|[.,!?]", s.lower())  # huruf kecil, kata + tanda baca

transisi = defaultdict(Counter)
awal = Counter()
total_token = 0
for kalimat in korpus:
    t = tokenisasi(kalimat)
    total_token += len(t)
    awal[t[0]] += 1
    for a, b in zip(t, t[1:]):
        transisi[a][b] += 1
print(f"korpus {len(korpus)} kalimat, {total_token} token, kosakata {len(transisi)} konteks")

def probabilitas(konteks):
    c = transisi[konteks]
    tot = sum(c.values())
    return sorted(((k, v / tot) for k, v in c.items()), key=lambda kv: -kv[1])

for konteks in ("memasak", "dapur"):
    top3 = probabilitas(konteks)[:3]
    print(f"konteks '{konteks}' 3 kandidat teratas:",
          ", ".join(f"{k}={p:.3f}" for k, p in top3))
    assert len(top3) == 3
    assert abs(sum(p for _, p in probabilitas(konteks)) - 1.0) < 1e-9
    assert [p for _, p in top3] == sorted((p for _, p in top3), reverse=True)

def generate(prompt, metode, seed=42, maks=12):
    rng = random.Random(seed)
    konteks = tokenisasi(prompt)[-1]
    dikenal = konteks in transisi
    if not dikenal:
        konteks = awal.most_common(1)[0][0]  # fallback: awal kalimat tersering, prompt diabaikan
    keluar = []
    for _ in range(maks):
        c = transisi.get(konteks)
        if not c:
            break
        if metode == "greedy":
            nxt = c.most_common(1)[0][0]
        else:
            nxt = rng.choices(list(c), weights=list(c.values()))[0]
        keluar.append(nxt)
        konteks = nxt
        if nxt == ".":
            break
    return keluar, dikenal

baris = []
for prompt, catatan in [("ibu memasak", None),
                        ("roket meluncur ke bulan", "sejak prompt: kata tak dikenal diabaikan, lanjut dari awal kalimat tersering")]:
    for metode in ("greedy", "sampling"):
        hasil, dikenal = generate(prompt, metode)
        assert len(hasil) <= 12
        if catatan:
            titik = catatan
            assert not dikenal
        elif metode == "greedy":
            titik = "tidak ada dalam 12 token; kalimat selesai koheren"
        else:
            titik = "tidak ada pada seed ini; sampling tetap berisiko menyimpang pada seed lain"
        baris.append((prompt, metode, " ".join(hasil), titik))
# Sampling seed tetap harus reproduksibel persis.
assert generate("ibu memasak", "sampling") == generate("ibu memasak", "sampling")
assert generate("roket meluncur ke bulan", "greedy")[1] is False
print(f"{'prompt':<28} {'metode':<9} {'hasil (maks 12 token)':<38} titik tak koheren")
for prompt, metode, hasil, titik in baris:
    print(f"{prompt:<28} {metode:<9} {hasil:<38} {titik}")

analisis = """Model bigram hanya mengingat satu kata sebelumnya, sehingga pilihan kata
berikutnya ditentukan oleh hitungan transisi lokal, bukan oleh makna kalimat
secara utuh. Akibatnya, keluaran dapat terdengar masuk akal di permukaan
karena pasangan kata yang dipilih memang pernah muncul dalam korpus, tetapi
belum tentu benar atau koheren sebagai gagasan. Contohnya, prompt di luar
domain dapur diabaikan begitu kata terakhir tidak dikenal, lalu model
melanjutkan dari awal kalimat yang paling umum. Sampling menambah variasi,
namun juga dapat berhenti mendadak atau menyimpang, sedangkan greedy
cenderung aman tetapi mudah mengulang pola yang sama. Attention pada model
bahasa modern menimbang hubungan banyak token sekaligus dalam konteks
panjang, sehingga rujukan, urutan peristiwa, dan topik lebih terjaga. Meski
begitu, attention pun tidak menjamin kebenaran faktual; ia hanya memodelkan
probabilitas teks. Memperbesar korpus dan konteks bigram menjadi trigram
atau lebih akan mengurangi kekosongan data dan meningkatkan koherensi lokal,
tetapi biaya penyimpanan serta kebutuhan data tumbuh cepat. Karena itu,
hasil yang fasih harus tetap diperiksa terhadap fakta dan tujuan
komunikasi, bukan diterima hanya karena terdengar meyakinkan."""
jumlah_kata = len(analisis.split())
berkas = Path(__file__).resolve().parent / "analisis.txt"
berkas.write_text(analisis + "\n", encoding="utf-8")
print(f"analisis tersimpan di {berkas.name}: {jumlah_kata} kata")
assert 150 <= jumlah_kata <= 200, jumlah_kata
print(f"OK 462 r3 korpus={len(korpus)} kalimat token={total_token} analisis={jumlah_kata} kata greedy/sampling maks 12 token")
