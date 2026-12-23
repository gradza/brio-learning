# 457 Komentar produk React Native (review ronde 3).
# PENGGANTI JUJUR: React Native tidak dijalankan di VM ini. Artefak
# KomentarProduk.tsx diperiksa token wajibnya; logika kirim dan virtualisasi
# FlatList disimulasikan di Python dengan model yang dinyatakan terbuka.
import math
import textwrap
from pathlib import Path

tsx = (Path(__file__).parent / "KomentarProduk.tsx").read_text()
wajib = ["SafeAreaView", "<View", "KeyboardAvoidingView",
         'behavior={Platform.OS === "ios" ? "padding" : "height"}',
         "length: 15", "FlatList", "keyExtractor={(item) => item.id}",
         "ListEmptyComponent", "TextInput", "Pressable", ">Kirim</Text>",
         "const bisaKirim = teks.trim().length > 0",
         "disabled={!bisaKirim}",
         "style={({ pressed }) => [",
         "pressed && styles.tombolDitekan",
         "minHeight: 48", "setKomentar((prev) => [...prev, baru])",
         'setTeks("")', "scrollToEnd({ animated: true })",
         "Platform.select", "shadowColor", "shadowOffset", "shadowOpacity",
         "shadowRadius", "elevation: 3", "maxWidth: \"85%\"",
         "initialNumToRender={10}", "windowSize={5}"]
for token in wajib:
    assert token in tsx, f"token hilang di tsx: {token}"
assert tsx.count("minHeight: 48") == 2  # input dan tombol, keduanya >= 44
print(f"artefak KomentarProduk.tsx: {len(wajib)} token wajib, 15 komentar awal, "
      "tombol/input minHeight 48 (>=44)")

# --- Model logika kirim yang meniru state di tsx ---
class LayarKomentar:
    def __init__(self, awal):
        self.komentar = list(awal)
        self.teks = ""
        self.scroll_ke_terbaru = 0
        self._urut = len(awal)
    @property
    def bisa_kirim(self):
        return self.teks.strip() != ""
    @property
    def tampil_kosong(self):
        return len(self.komentar) == 0  # ListEmptyComponent
    def kirim(self):
        if not self.bisa_kirim:
            return False  # tombol nonaktif: spasi saja ditolak, state tak berubah
        self._urut += 1
        self.komentar.append({"id": f"komentar-{self._urut}", "penulis": "Saya",
                              "teks": self.teks.strip()})
        self.teks = ""
        self.scroll_ke_terbaru += 1
        return True

awal = [{"id": f"komentar-{i + 1}", "penulis": f"Pembeli {i + 1}",
         "teks": f"Komentar pembeli {i + 1} tentang produk ini."}
        for i in range(15)]
layar = LayarKomentar(awal)
assert len(layar.komentar) == 15 and not layar.tampil_kosong
assert LayarKomentar([]).tampil_kosong

layar.teks = "   "
assert not layar.bisa_kirim and layar.kirim() is False
assert len(layar.komentar) == 15 and layar.scroll_ke_terbaru == 0
print("input hanya spasi: Kirim nonaktif, kirim ditolak, komentar tetap 15")

layar.teks = "  Produknya bagus!  "
assert layar.bisa_kirim and layar.kirim() is True
assert len(layar.komentar) == 16 and layar.teks == ""
assert layar.komentar[-1] == {"id": "komentar-16", "penulis": "Saya",
                              "teks": "Produknya bagus!"}
assert layar.scroll_ke_terbaru == 1
print("kirim valid: komentar 15 -> 16 (id komentar-16), input kosong, scroll ke terbaru 1x")

# Komentar panjang membungkus (model lebar gelembung 32 karakter), tidak terpotong.
panjang = ("Kualitasnya bagus sekali dan pengirimannya cepat, tetapi kemasannya "
           "perlu diperbaiki agar tidak penyok di perjalanan.")
layar.teks = panjang
assert layar.kirim() is True and len(layar.komentar) == 17
baris = textwrap.wrap(layar.komentar[-1]["teks"], width=32)
assert len(baris) > 3 and all(len(b) <= 32 for b in baris)
assert " ".join(baris) == panjang  # utuh, hanya dibungkus
print(f"komentar panjang {len(panjang)} karakter membungkus jadi {len(baris)} baris "
      f"(maks 32/baris), teks utuh tidak terpotong")
id_semua = [k["id"] for k in layar.komentar]
assert len(id_semua) == len(set(id_semua)) == 17  # key stabil dan unik

# --- Virtualisasi: 2.000 notifikasi, FlatList vs ScrollView ---
# Model: viewport 720dp, item 72dp -> 10 terlihat; windowSize=5 ->
# jendela render 5 viewport = 50 item maksimum terpasang.
VIEWPORT, ITEM_H, WINDOW = 720, 72, 5
terlihat = math.ceil(VIEWPORT / ITEM_H)
jendela = math.ceil(WINDOW * VIEWPORT / ITEM_H)
assert terlihat == 10 and jendela == 50

def flatlist_terpasang(n, offset=0, initial=10):
    if n == 0:
        return 0
    if offset == 0:
        return min(n, initial)
    pertama = offset // ITEM_H
    awal_j = max(0, pertama - (jendela - terlihat) // 2)
    akhir_j = min(n, awal_j + jendela)
    awal_j = max(0, akhir_j - jendela)
    return akhir_j - awal_j

def scrollview_terpasang(n):
    return n  # ScrollView memasang SEMUA anak sekaligus

for n in (0, 15, 2000):
    print(f"n={n:5d} FlatList awal={flatlist_terpasang(n):3d} "
          f"tengah={flatlist_terpasang(n, offset=max(0, n // 2) * ITEM_H):3d} "
          f"ScrollView={scrollview_terpasang(n):5d}")
assert flatlist_terpasang(2000) == 10
tengah = flatlist_terpasang(2000, offset=1000 * ITEM_H)
akhir = flatlist_terpasang(2000, offset=1999 * ITEM_H)
assert tengah == 50 and akhir == 50 and scrollview_terpasang(2000) == 2000
hemat = 100 * (1 - tengah / 2000)
print(f"2000 notifikasi: FlatList memasang {tengah} item vs ScrollView 2000 "
      f"(hemat {hemat:.1f}% node), terlihat di layar {terlihat}")
assert hemat == 97.5
print("Kesimpulan: state komentar + trim menjaga tombol Kirim jujur, "
      "KeyboardAvoidingView/Platform menangani beda iOS-Android, dan FlatList "
      "menjaga biaya render ~konstan berapa pun panjang daftarnya.")
print("OK 457 r3 15 komentar, spasi ditolak, kirim+scroll, bungkus panjang, "
      "FlatList 50 vs ScrollView 2000")
