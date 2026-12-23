# 457 React Native FlatList (review ronde 2).
# PENGGANTI JUJUR: React Native tidak dijalankan di VM ini. Artefak
# KatalogProduk.tsx diperiksa token wajibnya, dan virtualisasi FlatList
# disimulasikan di Python dengan model jendela render yang dinyatakan terbuka.
import math
from pathlib import Path

tsx = (Path(__file__).parent / "KatalogProduk.tsx").read_text()
wajib = ["FlatList", "keyExtractor={(item) => item.id}", "renderProduk",
         "ListEmptyComponent", "Pressable", "minHeight: 48", "android_ripple",
         "Platform.select", "opacity: pressed ? 0.6 : 1", "SafeAreaView",
         "<Text", "shadowColor", "shadowOffset", "shadowOpacity",
         "shadowRadius", "elevation: 3", "length: 30",
         "initialNumToRender={10}", "windowSize={5}"]
for token in wajib:
    assert token in tsx, f"token hilang di tsx: {token}"
print(f"artefak KatalogProduk.tsx: {len(wajib)} token wajib ditemukan, katalog 30 produk")

# Model virtualisasi: viewport 720dp, tinggi item 96dp -> 8 terlihat.
# windowSize=5 -> jendela render 5 viewport (2 di atas, 1 terlihat, 2 di bawah)
# = ceil(5*720/96) = 38 item maksimum terpasang, berapa pun panjang daftar.
VIEWPORT, ITEM_H, WINDOW = 720, 96, 5
terlihat = math.ceil(VIEWPORT / ITEM_H)
jendela = math.ceil(WINDOW * VIEWPORT / ITEM_H)
assert terlihat == 8 and jendela == 38

def flatlist_terpasang(n, offset=0, initial=10):
    if n == 0:
        return 0  # ListEmptyComponent tampil, bukan item
    if offset == 0:
        return min(n, initial)  # initialNumToRender
    pertama_terlihat = offset // ITEM_H
    awal = max(0, pertama_terlihat - (jendela - terlihat) // 2)
    akhir = min(n, awal + jendela)
    awal = max(0, akhir - jendela)
    return akhir - awal

def scrollview_terpasang(n):
    return n  # ScrollView memasang SEMUA anak sekaligus

for n in (0, 30, 1000):
    print(f"n={n:5d} FlatList awal={flatlist_terpasang(n):3d} "
          f"tengah={flatlist_terpasang(n, offset=max(0, n // 2) * ITEM_H):3d} "
          f"ScrollView={scrollview_terpasang(n):5d}")

assert flatlist_terpasang(0) == 0 and scrollview_terpasang(0) == 0
assert flatlist_terpasang(30) == 10                      # render awal katalog
assert flatlist_terpasang(30, offset=15 * ITEM_H) == 30  # katalog kecil: semua muat jendela
assert flatlist_terpasang(1000) == 10
tengah = flatlist_terpasang(1000, offset=500 * ITEM_H)
akhir = flatlist_terpasang(1000, offset=999 * ITEM_H)
assert tengah == 38 and akhir == 38 and scrollview_terpasang(1000) == 1000
penghematan = 100 * (1 - tengah / 1000)
print(f"1000 item: FlatList memasang {tengah} item vs ScrollView 1000 "
      f"(hemat {penghematan:.1f}% node terpasang); terlihat di layar {terlihat}")
assert penghematan > 96
print("daftar kosong -> ListEmptyComponent; daftar penuh 30 -> item + key stabil produk-<id>")
print("Kesimpulan: FlatList hanya memasang jendela di sekitar viewport sehingga "
      "biaya render/memori ~konstan terhadap n; ScrollView tumbuh linear dan "
      "cocok hanya untuk konten pendek yang memang semua harus terpasang.")
print("OK 457 r2 FlatList 38 vs ScrollView 1000 item, katalog 30, kosong tertangani")
