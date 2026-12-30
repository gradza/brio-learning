# Catatan 606 — RAG: Menghubungkan LLM ke Dokumen Sendiri

Alur RAG: dokumen → chunking → embedding tiap chunk → simpan vektor →
pertanyaan di-embedding → ambil chunk termirip (retrieval) → LLM menjawab
berlandaskan chunk itu (bisa dikutip sumbernya).

Praktik di `main.py` (substitusi jujur: tanpa embedding/LLM):
- 5 paragraf catatan belajar dipecah jadi chunk maks. 18 kata.
- Retrieval = skor TF kata kunci (tumpang tindih kata pertanyaan–chunk).
- Uji 3 pertanyaan: 2 ketemu chunk benar.

Pertanyaan yang GAGAL: "Bagaimana cara mencadangkan kredensial
penandatangan agar tidak hilang?" — chunk benar berbunyi "Kunci
penandatanganan aplikasi harus dicadangkan...". Penyebab: pencarian kata
kunci buta sinonim ("kredensial" ≠ "kunci", "penandatangan" ≠
"penandatanganan" sebagai token utuh), skornya kalah dari chunk lain.
Ini persis celah yang ditutup embedding: vektor makna menempatkan
"kredensial penandatangan" dekat "kunci penandatanganan" walau kata-katanya
berbeda. Kegagalan lain yang mungkin: chunking memotong konteks di tengah
kalimat penting — di sini chunk 18 kata masih utuh per gagasan.

## Kuis
"Peran embedding dalam RAG adalah..."
Jawaban: idx1 — "Mengubah teks menjadi vektor yang mewakili makna untuk
pencarian kemiripan". Alasan: kemiripan vektor menangkap kedekatan makna
(sinonim/parafrase), bukan sekadar kata yang sama; bukan kompresi,
terjemahan, atau enkripsi.
