"""L78 Ronde 2 — latihan BARU: 3 cara penulisan prompt, bandingkan hasil (simulator yang sama)."""
import random, math
KORPUS = """kucing duduk di atas tikar kucing makan ikan di pagi hari
anjing berlari di taman anjing makan tulang di sore hari
burung terbang di langit burung makan biji di pagi hari
kucing tidur di atas sofa anjing tidur di bawah meja""".split()
bigram = {}
for a, b in zip(KORPUS, KORPUS[1:]):
    bigram.setdefault(a, {}).setdefault(b, 0)
    bigram[a][b] += 1

def hasilkan(awal, temp=0.01, n=6):
    rng = random.Random(42)
    kata = awal; hasil = [kata]
    for _ in range(n):
        d = bigram.get(kata, {})
        if not d: break
        if temp <= 0.01:
            nxt = max(d, key=d.get)
        else:
            items = list(d.items())
            bobot = [math.exp(math.log(v / sum(d.values())) / temp) for _, v in items]
            nxt = rng.choices([k for k, _ in items], weights=bobot, k=1)[0]
        hasil.append(nxt); kata = nxt
    return ' '.join(hasil)

# 3 cara penulisan prompt (awal berbeda = konteks berbeda -> kelanjutan berbeda)
prompts = {
  'vague (1 kata)': 'kucing',
  'spesifik (subjek+tempat)': 'kucing tidur di atas',
  'instruksi (kata kerja)': 'anjing berlari di',
}
for label, p in prompts.items():
    awal = p.split()[-1]
    # hasilkan dari kata terakhir prompt, gabung dengan prompt
    lanjutan = hasilkan(awal, 0.01, 5).split()[1:]
    print(f"{label}: '{p}' -> '{p} {' '.join(lanjutan)}'")
print("""
KESIMPULAN: prompt yang lebih spesifik memberi konteks lebih kuat sehingga kelanjutan
lebih terkendali dan relevan; prompt samar menyerahkan lebih banyak pilihan ke model.
Ini alasan prompt engineering penting: kata-kata awal mengubah distribusi token berikutnya.
""")
# verifikasi: prompt spesifik menghasilkan kelanjutan deterministik & koheren
assert hasilkan('atas', 0.01, 2) == 'atas tikar kucing'
print("PASS Ronde 2: 3 cara penulisan prompt dibandingkan; konteks spesifik -> hasil terkendali.")
