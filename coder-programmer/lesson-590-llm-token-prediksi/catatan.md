# 590 — Bagaimana LLM Bekerja: Token dan Prediksi Kata Berikutnya
Track: AI & Machine Learning | 26 Des 2026

## Konsep (kata sendiri)
LLM membaca token — potongan teks berupa kata utuh, bagian kata, atau tanda baca — bukan kata seperti manusia. Tiap token jadi vektor angka (makna+posisi), transformer memproses hubungan antar-token dalam konteks. Tugas inti pelatihan awal sangat sederhana: memprediksi token berikutnya; dari miliaran contoh, model belajar pola bahasa/fakta/penalaran. Saat menjawab, model menghasilkan satu token, menambahkannya ke konteks, lalu mengulang. Jumlah token menentukan biaya dan pemakaian batas konteks; bahasa yang kurang terwakili di vocab cenderung terpecah jadi lebih banyak token untuk makna yang sama.

## Latihan & uji
main.py: tokenizer greedy longest-match subword membandingkan kalimat Indonesia vs Inggris (kata umum utuh, programming/learning terpecah, kata langka kriptografi jadi banyak token), dan model bigram melatih prediksi token berikutnya dari korpus kecil lalu menghasilkan kelanjutan. Assert lulus.

## Kuis
Q: Tugas inti yang dilatihkan pada LLM selama pelatihan awal?
A: Memprediksi token berikutnya. Alasan: seluruh kemampuan lain muncul dari mengoptimalkan tugas sederhana ini dalam skala besar.

## Refleksi
Bigram mainan ini memperlihatkan intinya tanpa transformer: distribusi token berikut dari konteks, lalu sampling/argmax berulang.

## Catatan jujur
SIMULASI: tokenizer buatan sendiri (bukan tiktoken/daring) dan bigram, bukan LLM/transformer sungguhan. Lokal, tanpa commit GitHub.
