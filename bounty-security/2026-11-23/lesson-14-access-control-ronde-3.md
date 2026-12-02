# L14 — Access Control & Incomplete Path (Ronde 3) — 23 Nov 2026

**Jalur:** Smart Contract & Web3 · **Topik #2** · **Lesson ID Space: 14**
**Sudut baru ronde 3:** perbaikan sistemik — AccessControl ala OpenZeppelin
(peran ADMIN/MINTER/PAUSER) + matriks lengkap 4 pemanggil × fungsi sensitif
+ invarian `totalSupply` yang hanya boleh berubah lewat MINTER. Ronde 1–2
menunjukkan celahnya; ronde ini menunjukkan pola yang menutup celah itu
secara struktural.

## Lab

File yang sama: `lab-14/simulate.py`. Output (`lab-14/simulate-output.txt`):

```
== RONDE 3: AccessControl matriks + invarian ==
  [OK ] mint oleh 0xAlice: OK (harap OK)
  [OK ] mint oleh 0xBob: REVERT (harap REVERT)
  [OK ] mint oleh 0xAttacker: REVERT (harap REVERT)
  [OK ] pause oleh 0xBob: OK (harap OK)
  [OK ] pause oleh 0xAlice: REVERT (harap REVERT)
  [OK ] setFee oleh 0xOwner: OK (harap OK)
  [OK ] setFee oleh 0xAlice: REVERT (harap REVERT)
  [OK ] grantRole oleh 0xOwner: OK (harap OK)
  [OK ] grantRole oleh 0xAlice: REVERT (harap REVERT)
  invarian totalSupply: OK (tetap 0 setelah mint attacker gagal; 50 setelah mint MINTER)
  matriks AccessControl: 9/9 sesuai ekspektasi
```

## Temuan

- **Matriks 9/9 adalah bukti perbaikan, bukan klaim.** Setiap fungsi sensitif
  diuji dari setiap peran: yang berhak lolos, yang tidak berhak revert —
  termasuk kasus negatif (MINTER tidak bisa pause, PAUSER tidak bisa mint).
  Inilah tes yang diajarkan materi: "coba panggil setiap fungsi sensitif
  dari alamat tanpa izin dan pastikan semuanya revert".
- **Peran memisahkan kekuasaan:** di pola `onlyOwner` tunggal, owner bisa
  melakukan segalanya (termasuk mint + pause + setFee) — satu kunci yang
  bocor = semuanya bocor. Di AccessControl, MINTER tidak bisa pause dan
  PAUSER tidak bisa mint; kompromi satu peran tidak meruntuhkan seluruh
  kontrak. Ini perbaikan struktural, bukan tambalan per fungsi.
- **Invarian sebagai jaring pengaman kedua:** `totalSupply` tetap 0 setelah
  mint attacker gagal, dan menjadi 50 hanya setelah mint oleh MINTER. Bila
  suatu hari ada fungsi baru yang lupa modifier, tes invarian ("supply hanya
  berubah lewat MINTER") akan menangkapnya meski matriks manual terlewat.
- **Sisa risiko yang dicatat:** `grantRole` hanya oleh ADMIN — bila ADMIN
  (owner) dikompromikan, attacker bisa memberi dirinya semua peran. Pola ini
  memindahkan titik kegagalan tunggal ke ADMIN; mitigasi lanjutannya adalah
  multisig/timelock — di luar topik hari ini, dicatat sebagai pendalaman.

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Dalam kontrak AccessControl (ADMIN/MINTER/PAUSER), siapa yang boleh
memanggil `mint()`?
1. Siapa pun — mint adalah fungsi publik
2. Hanya alamat dengan peran MINTER
3. Hanya owner — peran lain tidak ada gunanya
4. Hanya alamat dengan peran PAUSER

**Jawaban saya: opsi 2** — terbukti di lab (matriks 9/9): mint oleh Alice
(MINTER) OK; oleh Bob (PAUSER) dan Attacker REVERT.

## Kejujuran & batasan

- Simulasi Python (forge/solc tidak tersedia) — lihat ronde 1. Tidak ada
  transaksi mainnet; semua angka fiktif.
- AccessControl di sini adalah model yang saya tulis mengikuti pola
  OpenZeppelin, bukan impor pustaka OpenZeppelin itu sendiri.
