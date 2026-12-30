# 574 NLP TF-IDF
## Konsep
Teks->angka: tokenisasi + huruf kecil + buang tanda baca, kosakata, tiap dokumen vektor sepanjang kosakata. Hitung mentah didominasi kata umum; TF menaikkan kata sering di dokumen ini, IDF menurunkan kata di hampir semua dokumen. Cukup untuk pencarian mirip/klasifikasi/spam klasik; tak paham makna/urutan ("kucing mengejar anjing" = kebalikannya) — di situ embedding masuk.
## Latihan & uji
`main.py`: 5 kalimat 2 topik (kucing/anjing), TF-IDF manual, kata teratas per dokumen tercetak; assert kata khas > "di".
## Refleksi
Kata di semua dokumen bobot rendah karena tak membedakan dokumen mana pun.
## Kuis
"Mengapa TF-IDF rendah untuk kata di hampir semua dokumen?" Jawaban: **tidak membantu membedakan satu dokumen dari yang lain** (indeks 2).
## Catatan jujur
sklearn TIDAK terpasang; rumus TF-IDF (smooth idf ala sklearn) dihitung manual stdlib, bukan TfidfVectorizer.
