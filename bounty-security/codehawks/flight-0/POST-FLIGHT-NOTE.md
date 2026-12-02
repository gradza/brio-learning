# Post-Flight Note — Flight 0 (Puppy Raffle #2 + PasswordStore #1)

**Tanggal:** 1 Des 2026 · **Waktu kerja:** ~1,5 jam (baca + audit + 5 PoC + laporan) · **Mode:** praktik offline, TIDAK disubmit ke CodeHawks, tidak ada akun dibuat, tidak ada biaya.

## Hasil: 5 finding ber-PoC dari 5 hipotesis yang diuji (target 2/repo tercapai)

| ID | Finding | Severity | Bukti PoC |
|---|---|---|---|
| F-PR-01 | Reentrancy `refund()` menguras seluruh saldo | High | `testPoCRefundReentrancyDrainsRaffle` — penyerang terima 5 ETH (haknya 1 ETH), saldo raffle 0 |
| F-PR-02 | RNG `selectWinner()` dapat diprediksi penuh | Medium | `testPoCSelectWinnerRandomnessIsPredictable` — penyerang menang deterministik, terima 3,2 ETH + 1 NFT |
| F-PR-03 | `withdrawFees()` terkunci permanen oleh 1 wei paksa | Medium | `testPoCWithdrawFeesBrickedByOneWei` — fee 0,8 ETH tak bisa ditarik selamanya |
| F-PS-01 | `setPassword()` tanpa access control | High | `testPoCNonOwnerCanOverwritePassword` — owner membaca nilai penyerang |
| F-PS-02 | Password `private` terbaca dari storage slot 1 | High | `testPoCPasswordReadableFromStorageByAnyone` — bocor utuh via `eth_getStorageAt` |

Semua PoC hijau: Puppy Raffle 21/21 test (18 existing + 3 PoC), PasswordStore 4/4 (2 + 2). Baseline sebelum audit juga hijau (18/18 dan 2/2). Toolchain: forge 1.10.1 diinstall baru di mesin ini (sebelumnya belum ada).

## Tervalidasi vs tidak (hipotesis yang dibuang — 3 buah)

1. **H4 — cek duplikat `enterRaffle` O(n²) → DoS gas.** Dibuang sebagai finding: gas memang naik kuadratik, tapi membuktikan "brick" butuh ratusan pemain × 1 ETH — biaya griefing jatuh ke penyerang sendiri. Dicatat sebagai observasi Low/QA, bukan Medium.
2. **H5 — `selectWinner` memilih slot `address(0)` hasil refund → `_safeMint(0)` revert.** Dibuang: revert membatalkan seluruh tx termasuk perubahan state; ronde bisa diulang pemanggil lain. Tidak ada kerugian persisten.
3. **H6 — `enterRaffle([])` saat array kosong → `players.length - 1` underflow (0.7.6 unchecked) → loop OOG.** Dibuang: hanya merugikan pemanggil sendiri (self-grief). Bukan kerugian protokol.

Pelajaran: **PoC dulu, klaim kemudian** — 3 dari 8 hipotesis awal gugur saat diuji, dan ketiganya tampak meyakinkan di atas kertas. Tanpa PoC, ketiganya akan jadi finding invalid.

## Pola yang (hampir) terlewat

- **Cek kesetaraan saldo persis (`balance == totalFees`)** — pola DoS/griefing ini tidak ada di 8 pola prioritas saya sebagai item eksplisit; saya menemukannya dari membaca `withdrawFees` baris per baris, bukan dari checklist. Checklist menangkapnya hanya lewat "DoS/griefing" umum.
- **Asimetri proteksi baca vs tulis (PasswordStore)** — `getPassword` dicek, `setPassword` tidak. Pola "satu fungsi dicek, fungsi saudaranya tidak" layak jadi item cek tersendiri, bukan sekadar "access control hilang" umum.
- **Underflow 0.7.6 di `players.length - 1`** — mengingatkan bahwa versi solc lama tidak punya checked arithmetic; di flight Solidity modern (0.8.x) pola ini hilang, tapi di repo lama tetap hidup.

## 1 aturan baru untuk checklist

**Aturan #9 — "Cek saudara kembar":** untuk setiap fungsi yang punya cek keamanan (access control, validasi, state update), periksa fungsi lain yang menyentuh state/variabel yang sama — bila saudaranya tidak punya cek yang setara, itu kandidat finding. (Bukti: F-PS-01 — `getPassword` dicek, `setPassword` tidak; dan F-PR-01 — `selectWinner` update state sebelum kirim ETH, `refund` tidak.)

## Yang tertunda / catatan

- **AI Flight #1 (1 Des, setup akun):** belum jalan — butuh keputusan Melatix soal pemilik akun CodeHawks (§8 rencana 29 Nov). Flight 0 tidak terblokir olehnya dan tidak membutuhkannya.
- **H4 (DoS gas `enterRaffle`)** dicatat sebagai observasi Low, bukan finding ber-PoC penuh — bila suatu hari ada waktu, PoC pengukuran gas kuadratik bisa ditambahkan, tapi bukan prioritas.
- **Pelajaran harian 1 Des** tetap jalan terpisah — flight ini praktik, bukan pengganti pelajaran.
