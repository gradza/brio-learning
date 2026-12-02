import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, os
rng = np.random.default_rng(42)
x = rng.normal(170, 10, 200); y = rng.normal(65, 12, 200) + (x-170)*0.5
fig, axes = plt.subplots(1, 2, figsize=(10,4))
axes[0].scatter(x, y, s=10, alpha=0.6); axes[0].set_title('Tinggi vs Berat')
axes[1].hist(x, bins=15); axes[1].set_title('Distribusi tinggi')
fig.savefig('lesson-56-visualisasi-data/round2_scatter_hist.png', dpi=100)
r = np.corrcoef(x, y)[0,1]
assert os.path.getsize('lesson-56-visualisasi-data/round2_scatter_hist.png') > 5000
print(f'L56R2 korelasi tinggi-berat r = {r:.3f} (positif, sesuai konstruksi 0.5/unit)')
print('L56R2 PASS')
