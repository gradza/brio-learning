# 445 Fine-Tuning LLM
- Urutan: prompt -> RAG (fakta berubah) -> fine-tune (perilaku/format/gaya konsisten) dengan data bersih + eval terpisah.
- Pisahkan data latih/uji, buat rubrik, ukur baseline dulu; fine-tune tanpa eval = menebak.
- Kuis: katalog berubah tiap jam = RAG mengambil katalog terbaru saat pertanyaan diajukan.
