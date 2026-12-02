import re, numpy as np
from collections import Counter
def tok(t): return re.findall(r"[a-z]+", t.lower())
docs = ["kucing suka makan ikan", "anjing suka makan tulang", "kucing dan anjing adalah hewan peliharaan", "ikan berenang di air"]
vocab = sorted({t for d in docs for t in tok(d)})
N = len(docs)
df = Counter()
for d in docs:
    for w in set(tok(d)): df[w] += 1
idf = {w: np.log(N / df[w]) + 1 for w in vocab}
def tfidf(d):
    c = Counter(tok(d)); return np.array([c.get(w, 0) * idf[w] for w in vocab])
M = np.stack([tfidf(d) for d in docs])
M = M / np.linalg.norm(M, axis=1, keepdims=True)
q = tfidf("kucing makan ikan"); q = q / np.linalg.norm(q)
sim = M @ q
ranking = np.argsort(-sim)
print('L62R2 kemiripan query "kucing makan ikan":', [(docs[i], round(float(sim[i]), 3)) for i in ranking])
assert ranking[0] == 0 and sim[0] > sim[3]
print('L62R2 PASS')
