# 142 R2 — Etika AI, audit kontrafaktual
Ambang ditetapkan sebelum uji: selisih >5 poin atau alasan menyebut atribut sensitif =
belum layak. 6 pasang sintetis (bukan data asli; nomor telepon fiktif tidak diulang dalam
alasan), rubrik sama, skor hanya dari nilai+pengalaman -> selisih 0 semua pasangan.
Keputusan: GO DENGAN PENGAWASAN MANUSIA, bukan GO penuh: sampel kecil buatan sendiri tidak
membuktikan ketiadaan bias model nyata. Mitigasi: anonimisasi, rubrik terstruktur, review
manusia, pencatatan keputusan, jalur banding. Batasan: n=6, penanda terbatas, scorer
deterministik bukan LLM; perlu audit lebih besar pada sistem nyata sebelum keputusan nyata.
Kuis: ringkasan memuat gaji+kesehatan -> anonimkan, batasi akses, verifikasi ke transkrip.
