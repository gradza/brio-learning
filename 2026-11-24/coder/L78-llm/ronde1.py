"""L78 Ronde 1 — LLM (latihan Space): 1 prompt sama di 3 temperature.
SUBSTITUSI: tidak ada LLM lokal (tanpa PyTorch/GPU) — dipakai simulator prediksi token
n-gram + sampling temperature di Python, perilaku yang sama: temperature rendah -> deterministik,
temperature tinggi -> acak/bervariasi."""
import random, math
# Model n-gram kecil (bigram) yang "dilatih" dari beberapa kalimat contoh
KORPUS = """kucing duduk di atas tikar kucing makan ikan di pagi hari
anjing berlari di taman anjing makan tulang di sore hari
burung terbang di langit burung makan biji di pagi hari
kucing tidur di atas sofa anjing tidur di bawah meja""".split()
bigram = {}
for a, b in zip(KORPUS, KORPUS[1:]):
    bigram.setdefault(a, {}).setdefault(b, 0)
    bigram[a][b] += 1

def distribusi(kata):
    d = bigram.get(kata, {})
    total = sum(d.values()) or 1
    return {k: v / total for k, v in d.items()}

def sampling(kata, temp, rng):
    probs = distribusi(kata)
    if not probs:
        return None
    if temp <= 0.01:  # greedy: token paling mungkin
        return max(probs, key=probs.get)
    # softmax dengan temperature
    items = list(probs.items())
    bobot = [math.exp(math.log(p) / temp) for _, p in items]
    return rng.choices([k for k, _ in items], weights=bobot, k=1)[0]

def hasilkan(awal, temp, seed, n=8):
    rng = random.Random(seed)
    kata = awal; hasil = [kata]
    for _ in range(n):
        nxt = sampling(kata, temp, rng)
        if nxt is None: break
        hasil.append(nxt); kata = nxt
    return ' '.join(hasil)

prompt = 'kucing'
print(f"Prompt: '{prompt}' (model bigram, 8 token)")
for temp, label in ((0.01, 'rendah (greedy)'), (0.7, 'sedang'), (1.5, 'tinggi')):
    outs = [hasilkan(prompt, temp, s) for s in (1, 2, 3)]
    print(f"Temperature {label}:")
    for o in outs: print(f"   {o}")
    unik = len(set(outs))
    print(f"   -> {unik} hasil berbeda dari 3 seed (rendah=1 deterministik, tinggi lebih variatif)")
    if temp <= 0.01: assert unik == 1
print("""
KESIMPULAN: temperature rendah selalu memilih token paling mungkin (hasil sama tiap seed);
temperature tinggi menyebar peluang sehingga hasil bervariasi dan bisa tidak masuk akal.
Inilah yang diprediksi LLM: token/kata berikutnya yang paling mungkin muncul.
""")
print("PASS Ronde 1: 3 temperature dibandingkan pada prompt yang sama dengan simulator n-gram.")
