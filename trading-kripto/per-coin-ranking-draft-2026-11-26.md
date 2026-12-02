# Ranking per koin/token — DRAFT snapshot 26 Nov 2026 07:57 WIB

**Status: DRAFT — JANGAN dipakai sebagai hasil akhir.** Perintah Melatix 07:57 WIB: ranking dihitung
TERAKHIR, di evaluasi akhir (MK #1–#4: 26 Nov 22:00 WIB; own-method v1+v2: 2 Des 22:00 WIB),
dihitung fresh dari paper_ledger.json final saat itu. File ini hanya snapshot pagi untuk referensi.

Metode hitung: per koin, dari posisi closed saja — jumlah TP (close_reason tp), SL (sl),
expired/timeout (alasan lain), total R, avg R. Ranking per metode + gabungan #1–#4.

## Snapshot 07:57 WIB

### MK #1 baseline (122 pos, 117 closed)
Top: JUP n=5 TP=0 SL=1 exp=4 R=+7,00; PUMP n=3 TP=0 SL=0 exp=3 R=+6,00; MET/BONK/ZRO/HBAR R=+4,00 (semua exp, TP=0).
Bottom: NIGHT n=5 SL=5 R=−5,00; WLFI/ETHFI/SKY R=−3,00 (semua SL).

### MK #2 MTF (100 pos, 95 closed)
Top: JUP n=4 R=+8,00 (exp=4); PUMP n=3 R=+6,00 (exp=3); BONK/CRV/ZRO/HBAR R=+4,00.
Bottom: NIGHT R=−4,00; CAP/ZAMA R=−4,00; ETHFI/DGAI R=−3,00 (semua SL).

### MK #3 SL 0,5 ATR (118 pos, 107 closed)
Top: JUP n=4 R=+8,00 (exp=4); STRK n=5 SL=1 exp=4 R=+7,00; ENA/BTW/ZRO R=+4,00.
Bottom: NIGHT n=5 SL=5 R=−5,00; PI/SKY R=−3,00; DGAI/PENGU R=−2,00.

### MK #4 MTF + SL 0,5 ATR (91 pos, 80 closed)
Top: JUP n=4 R=+8,00 (exp=4); STRK n=4 SL=1 exp=3 R=+5,00; ENA/BTW/ZRO R=+4,00.
Bottom: NIGHT R=−4,00; CAP R=−4,00; DGAI/PENGU/ALGO R=−2,00.

### Own #6 v1.1 / #7 v2: 0 posisi — belum ada ranking (0 sinyal sampai 07:57 WIB).

### Gabungan #1–#4 (61 koin berbeda)
Top 10: JUP n=17 TP=0 SL=1 exp=16 R=+31,00; PUMP n=8 R=+16,00; ZRO n=8 R=+16,00;
STRK n=18 SL=7 exp=11 R=+15,00; AERO n=12 R=+12,00; HBAR n=6 R=+12,00;
BONK/ENA/BTW R=+10,00; MET n=4 R=+8,00.
Bottom 10: NIGHT n=18 SL=18 R=−18,00; CAP n=18 SL=16 R=−12,00; SKY n=10 SL=10 R=−10,00;
DGAI n=9 SL=9 R=−9,00; ZAMA n=12 SL=11 R=−9,00; PENGU/ALGO/SENT R=−8,00; KMNO/ETHFI R=−6,00.

## Pola yang terlihat di snapshot (untuk dicek ulang di evaluasi akhir)
- **TP=0 di semua top koin**: semua R positif besar datang dari close "expired" (timeout 48j close di harga
  pasar, +2R per posisi) — BUKAN dari TP1 kena. Artinya ranking ini lebih mengukur "koin yang uptrend
  48 jam" daripada ketepatan TP. Evaluasi akhir harus memisahkan: R dari TP vs R dari expired.
- **NIGHT konsisten terburuk** di semua 4 varian (18 SL, 0 TP, −18R gabungan). CAP juga buruk (−12R).
- **JUP konsisten terbaik** (+31R gabungan) tapi hampir semua dari expired, bukan TP.
