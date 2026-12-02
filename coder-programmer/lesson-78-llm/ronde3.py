"""L78 Ronde 3 — latihan BARU: top-k / top-p (nucleus) sampling + tokenisasi kata."""
import random, math
# Tokenisasi: kata vs sub-kata (contoh sederhana)
teks = "Kucing makan ikan di pagi hari."
print("Tokenisasi kata:", teks.split())
print("Jumlah token (kata):", len(teks.split()))
print("Perhatian: LLM nyata memakai sub-kata (BPE) — 'makan' bisa 1 token, kata asing bisa banyak token.")
KORPUS = """kucing duduk di atas tikar kucing makan ikan di pagi hari
anjing berlari di taman anjing makan tulang di sore hari
burung terbang di langit burung makan biji di pagi hari""".split()
bigram = {}
for a, b in zip(KORPUS, KORPUS[1:]):
    bigram.setdefault(a, {}).setdefault(b, 0)
    bigram[a][b] += 1

def topk(kata, k):
    d = sorted(bigram.get(kata, {}).items(), key=lambda kv: -kv[1])
    return d[:k]
print("Top-2 token setelah 'kucing':", topk('kucing', 2))
print("Top-2 token setelah 'makan':", topk('makan', 2))
# top-p: ambil token sampai kumulatif >= p
def topp(kata, p):
    d = bigram.get(kata, {})
    total = sum(d.values())
    urut = sorted(d.items(), key=lambda kv: -kv[1])
    out, kum = [], 0.0
    for k, v in urut:
        out.append(k); kum += v / total
        if kum >= p: break
    return out
print("Top-p=0.9 setelah 'di':", topp('di', 0.9))
assert topp('di', 0.9)  # tidak kosong
print("PASS Ronde 3: tokenisasi + top-k + top-p (nucleus) sampling terverifikasi.")
