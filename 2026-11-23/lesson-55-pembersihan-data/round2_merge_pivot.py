import pandas as pd
produk = pd.DataFrame({'id': [1,2,3], 'nama': ['Kopi','Teh','Gula'], 'kategori': ['Minuman','Minuman','Bahan']})
jual = pd.DataFrame({'id_produk': [1,1,2,3,3,3], 'qty': [2,3,1,4,2,1], 'harga_str': ['25.000','25.000','15.000','12.000','12.000','12.000']})
jual['harga'] = jual['harga_str'].str.replace('.', '', regex=False).astype(int)
jual['total'] = jual['qty'] * jual['harga']
gab = jual.merge(produk, left_on='id_produk', right_on='id')
pivot = gab.pivot_table(index='kategori', values='total', aggfunc='sum')
assert pivot.loc['Minuman', 'total'] == 5*25000 + 15000
assert pivot.loc['Bahan', 'total'] == 7*12000
print('L55R2 pivot:\n', pivot.to_string())
print('L55R2 total keseluruhan = Rp', f"{gab['total'].sum():,}")
print('L55R2 PASS')
