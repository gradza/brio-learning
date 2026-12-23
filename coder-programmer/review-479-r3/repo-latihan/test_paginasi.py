from paginasi import halaman
data = list(range(1, 26))
assert halaman(data, 1, 10) == list(range(1, 11)), halaman(data, 1, 10)
assert halaman(data, 3, 10) == [21, 22, 23, 24, 25]
print('test lulus')
