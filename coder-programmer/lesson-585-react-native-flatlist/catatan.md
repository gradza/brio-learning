# 585 — React Native: Komponen Lintas Platform yang Terasa Native
Track: Mobile | 26 Des 2026

## Konsep (kata sendiri)
React Native memakai konsep React tetapi elemennya bukan HTML: View menggantikan div, Text wajib membungkus tulisan, Pressable menangani sentuhan, styling objek JS mirip CSS tanpa cascade, Flexbox arah bawaan kolom. Daftar panjang jangan di-map di ScrollView (semua item dirender, memori membengkak); FlatList memvirtualisasi — hanya item terlihat (+overscan) yang dirender — dan butuh keyExtractor stabil, biasanya id data. Keadaan kosong ditangani ListEmptyComponent.

## Latihan & uji
main.py memodelkan FlatList 40 catatan: render atas hanya jendela kecil (<=13), scroll menggeser jendela, mentok di item 40, data kosong -> keadaan kosong, tekan item bekerja, kunci unik. Assert lulus.

## Kuis
Q: Mengapa FlatList lebih baik daripada map di ScrollView untuk daftar sangat panjang?
A: Karena hanya merender item yang terlihat. Alasan: item di luar layar tidak dibuat, jadi memori dan waktu render tetap kecil berapa pun panjang daftarnya.

## Refleksi
Virtualisasi adalah pola yang sama di web (windowing): render yang terlihat, bukan yang ada.

## Catatan jujur
SIMULASI Python stdlib: tidak ada React Native/emulator; yang dilatih logika jendela render FlatList. Scroll/sentuhan nyata belum diuji di perangkat. Lokal, tanpa commit GitHub.
