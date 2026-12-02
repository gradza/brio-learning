import pandas as pd
df = pd.DataFrame({
    'nama': [' Ani ', 'BUDI', 'cici', 'Ani ', None, 'Dedi'],
    'kota': ['jakarta', 'Jakarta', 'BANDUNG', 'jakarta', 'Surabaya', None],
    'harga': ['Rp25.000', 'Rp30.000', 'Rp15.500', 'Rp25.000', 'Rp40.000', 'Rp12.000'],
    'jumlah': [2, 1, 3, 2, 1, 5]})
df['nama'] = df['nama'].str.strip().str.title()
df['kota'] = df['kota'].str.strip().str.title()
df['harga'] = df['harga'].str.replace('Rp', '', regex=False).str.replace('.', '', regex=False).astype(int)
df = df.dropna(subset=['nama']).drop_duplicates(subset=['nama', 'kota', 'harga', 'jumlah'])
df['total'] = df['harga'] * df['jumlah']
assert len(df) == 4, len(df)  # Ani duplikat hilang, baris tanpa nama hilang
assert df['total'].sum() == 25000*2 + 30000 + 15500*3 + 12000*5
print('L55R1 baris bersih =', len(df), '| total penjualan = Rp', f"{df['total'].sum():,}")
print(df.to_string(index=False))
print('L55R1 PASS')
