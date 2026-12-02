import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, os
kuartal = ['Q1','Q2','Q3','Q4']
a = [120, 150, 140, 180]; b = [100, 130, 160, 170]
x = np.arange(4); w = 0.35
fig, ax = plt.subplots(figsize=(8,4))
ax.bar(x - w/2, a, w, label='Toko A'); ax.bar(x + w/2, b, w, label='Toko B')
ax.set_xticks(x, kuartal); ax.legend(); ax.set_title('Penjualan kuartalan')
puncak = int(np.argmax(a)); ax.annotate(f'Puncak A: {a[puncak]}', xy=(puncak, a[puncak]), xytext=(puncak, a[puncak]+25), ha='center')
fig.savefig('lesson-56-visualisasi-data/round3_grouped.png', dpi=100)
assert sum(a) == 590 and sum(b) == 560
assert os.path.getsize('lesson-56-visualisasi-data/round3_grouped.png') > 5000
print(f'L56R3 total A=590 B=560, selisih=30, puncak A Q4=180')
print('L56R3 PASS')
