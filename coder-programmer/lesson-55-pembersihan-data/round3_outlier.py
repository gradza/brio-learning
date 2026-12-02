import pandas as pd, numpy as np
df = pd.DataFrame({
    'tanggal': ['2026-11-01','01/11/2026','2026-11-02','2026-11-03','2026-11-04','2026-11-05'],
    'toko': ['A','A','A','B','B','B'],
    'penjualan': [100, 120, 110, 130, 5000, 125]})
df['tanggal'] = pd.to_datetime(df['tanggal'], dayfirst=True, format='mixed')
q1, q3 = df['penjualan'].quantile([0.25, 0.75])
iqr = q3 - q1
batas = q3 + 1.5 * iqr
outlier = df[df['penjualan'] > batas]
bersih = df[df['penjualan'] <= batas].copy()
bersih['rata_toko'] = bersih.groupby('toko')['penjualan'].transform('mean')
assert len(outlier) == 1 and outlier.iloc[0]['penjualan'] == 5000
assert abs(bersih[bersih.toko == 'A']['rata_toko'].iloc[0] - 110) < 1e-9
assert abs(bersih[bersih.toko == 'B']['rata_toko'].iloc[0] - 127.5) < 1e-9
print(f'L55R3 Q1={q1} Q3={q3} batas={batas} outlier=5000 (1 baris) | rata A=110.0 B=127.5')
print('L55R3 PASS')
