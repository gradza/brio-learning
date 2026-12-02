import re, math
from collections import Counter, defaultdict
def tok(t): return re.findall(r"[a-z]+", t.lower())
latih = [
    ("saya suka produk ini sangat bagus", "positif"),
    ("pelayanan ramah dan cepat", "positif"),
    ("sangat menyenangkan sekali", "positif"),
    ("saya kecewa produk rusak", "negatif"),
    ("pelayanan buruk dan lambat", "negatif"),
    ("sangat mengecewakan sekali", "negatif"),
]
uji = [("produk bagus dan pelayanan ramah", "positif"), ("saya kecewa pelayanan lambat", "negatif"),
       ("sangat bagus sekali", "positif"), ("produk rusak mengecewakan", "negatif")]
hitung = defaultdict(Counter); jml = Counter(); vocab = set()
for teks, label in latih:
    jml[label] += 1
    for w in tok(teks): hitung[label][w] += 1; vocab.add(w)
def prediksi(teks):
    skor = {}
    for label in jml:
        s = math.log(jml[label] / sum(jml.values()))
        total = sum(hitung[label].values())
        for w in tok(teks):
            s += math.log((hitung[label][w] + 1) / (total + len(vocab)))
        skor[label] = s
    return max(skor, key=skor.get)
benar = sum(prediksi(t) == l for t, l in uji)
print('L62R3 prediksi uji:', [(t, prediksi(t), l) for t, l in uji])
print(f'L62R3 akurasi = {benar}/{len(uji)}')
assert benar == len(uji)
print('L62R3 PASS')
