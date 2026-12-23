# Review 136 ronde 2 — Pipeline ETL idempoten
Dedup/upsert per id_transaksi (toko_b menang konflik), baris melanggar masuk karantina beralasan (bukan dibuang diam-diam), run ulang hasil identik.
Kuis: duplikat saat rerun = idempotensi dilanggar; kunci unik + upsert/dedup saat load.
