import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, os
bulan = ['Jan','Feb','Mar','Apr','Mei','Jun']
jual = [120, 150, 130, 180, 200, 175]
fig, ax = plt.subplots(figsize=(8,4))
ax.plot(bulan, jual, marker='o'); ax.set_title('Penjualan 6 bulan'); ax.set_ylabel('Unit')
fig.savefig('lesson-56-visualisasi-data/round1_garis.png', dpi=100)
fig2, ax2 = plt.subplots(figsize=(8,4))
ax2.bar(['Kopi','Teh','Gula'], [250, 150, 120]); ax2.set_title('Penjualan per produk')
fig2.savefig('lesson-56-visualisasi-data/round1_batang.png', dpi=100)
assert os.path.getsize('lesson-56-visualisasi-data/round1_garis.png') > 5000
assert os.path.getsize('lesson-56-visualisasi-data/round1_batang.png') > 5000
print(f'L56R1 total 6 bln = {sum(jual)} unit, rata-rata = {np.mean(jual):.1f}, max Jun? tidak — max Mei 200')
print('L56R1 PASS')
