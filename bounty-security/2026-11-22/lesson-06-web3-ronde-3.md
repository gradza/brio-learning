# Bounty-Security — Hari 1, Ronde 3 (Mahir) — Lesson 06

- **ID:** 6
- **Jalur:** Smart Contract & Web3
- **Topik:** `tx.origin` vs `msg.sender` — Ethernaut Level 4 Telephone (phishing lewat kontrak perantara), pendalaman: layout storage + frame debugger
- **Tanggal studi:** 2026-11-22
- **Ronde:** 3 dari 3 (target: Mahir)
- **Status:** Ronde 3 selesai — Mahir: bisa menjelaskan ulang, membuktikan lewat simulasi lokal dengan storage slot + frame debugger, dan menjawab kuis dengan verifikasi
- **Aturan keras yang dipatuhi:** web3 hanya simulasi/fork/testnet lokal. TIDAK ADA
  transaksi mainnet, TIDAK ADA private key, TIDAK ADA test terhadap kontrak
  orang lain. Ethernaut TIDAK dimainkan di browser/wallet — level ini
  dikerjakan sebagai simulasi lokal atas logika yang sama persis.

---

## 0. Yang baru di ronde 3 (dibanding ronde 2)

Ronde 2 membuktikan serangan lewat simulasi 4 skenario. Ronde 3 memperdalam
dengan tiga alat baru, semuanya di `lab-06/simulate_telephone_r3.py`:

1. **Layout storage:** `owner` dipetakan ke **storage slot 0** (variabel
   state pertama, `address` 20 byte rata-kanan dalam slot 32 byte).
   `owner()` dimodelkan sebagai `SLOAD(0)`; `changeOwner` sebagai
   `SSTORE(0)`. Verifikasi takeover dilakukan dua arah: baca `SLOAD(0)`
   langsung **dan** panggil `owner()`.
2. **Frame debugger:** setiap external call dicatat sebagai frame di call
   stack (kedalaman, fungsi, `tx.origin`, `msg.sender`), dengan tabel
   snapshot saat frame terdalam aktif — perluasan tabel 3-hop ronde 2.
3. **"Deploy" + owner sebagai pemanggil:** `Attacker.sol` yang sudah ada
   di lab dipakai lagi (tidak ditulis ulang), lalu **pemilik lab (EOA
   owner) yang memanggil kontrak penyerang** — bukan penyerang, bukan
   panggilan langsung ke `changeOwner`. Inilah rangkaian kuis ronde 3.

### 0.1 Koreksi/nuansa yang ditemukan di ronde 3 (jujur, penting)

Kuis ronde 3 memakai **varian** `require(tx.origin == owner)` di
`changeOwner()` — itu **bukan** kode asli Ethernaut Telephone (aslinya
`if (tx.origin != msg.sender) { owner = _owner; }`, sudah dikoreksi di
ronde 2). Ronde 3 memodelkan **keduanya**: varian kuis sebagai
`TelephoneVariant` (Skenario B, B2, D) dan Telephone asli sebagai
`Telephone` (Skenario B3).

Nuansa baru yang ditemukan saat membangun Skenario B2: `Attacker.sol` di
lab memanggil `changeOwner(msg.sender)` — dan `msg.sender` **di dalam**
`attack()` adalah EOA yang memanggil `attack()`. Bila yang memanggil
`attack()` adalah **owner** (skenario phishing kuis), maka argumen yang
diteruskan adalah owner sendiri: cek `tx.origin == owner` **lolos** (tidak
revert), tetapi penulisan `owner := owner` adalah **no-op** — takeover
tidak terjadi. Penyerang sungguhan karena itu meng-hardcode alamatnya
sendiri sebagai argumen (`changeOwner(alamat penyerang)`, persis bunyi
kuis) — dimodelkan sebagai `AttackerQuiz`, forwarder satu fungsi dengan
pola yang sama persis seperti `Attacker.sol`, hanya argumennya alamat
penyerang. Lolosnya cek tidak otomatis berarti takeover; argumen
`_owner` ikut menentukan. Perbedaan ini dicatat eksplisit di header
`simulate_telephone_r3.py` supaya tidak ada yang salah kira.

---

## 1. Riset — diringkas dari ronde 2 (sumber sudah dibaca 2026-11-22)

| # | Sumber | URL |
|---|--------|-----|
| 1 | Solidity docs — Units and Globally Available Variables (`tx.origin`: sender of the transaction, full call chain; `msg.sender`: sender of the message, current call) | https://docs.soliditylang.org/en/v0.8.8/units-and-global-variables.html |
| 2 | Solidity docs — Security Considerations ("Never use `tx.origin` for authorization") | https://docs.soliditylang.org/en/breaking/security-considerations.html |
| 3 | Ethernaut Challenge #4 — Telephone (dev.to stermi): kode asli, solusi `Exploiter` | https://dev.to/stermi/ethernaut-challenge-4-solution-telephone-33bp |
| 4 | Ethernaut Solution — Tellico's Blog: kode asli + `TelephoneAttack` | https://blog.tellico.fun/posts/2022-07-08-ethernaut/ |
| 5 | Ethernaut Hacks Level 4: Telephone (forem nvnx) | https://forem.com/nvnx/ethernaut-hacks-level-4-telephone-1la1 |
| 6 | Ethernaut Lvl 4: Telephone (pacelliv) | https://practicaldev-herokuapp-com.freetls.fastly.net/pacelliv/ethernaut-lvl-4-telephone-14b |
| 7 | Ronde 1 + ronde 2 lesson ini | `lesson-06-web3-ronde-1.md`, `lesson-06-web3-ronde-2.md` |

Tambahan ronde 3 (konsep storage, tanpa sumber baru yang perlu dibaca —
aturan layout Solidity yang sudah dipakai sejak ronde 1): variabel state
ditempatkan berurutan mulai slot 0; `address public owner` sebagai
variabel pertama menempati slot 0 sendirian (20 byte < 32 byte, tidak
di-packing dengan variabel lain karena ia satu-satunya); getter
`owner()` yang digenerate compiler membaca slot itu (`SLOAD 0`).

### 1.1 Dua definisi yang harus dihafal (diulang, karena ini inti Mahir)

- **`tx.origin`**: EOA penanda tangan transaksi. **Tetap sama di semua
  frame** dalam satu transaksi, berapa pun panjang rantai call-nya.
- **`msg.sender`**: pemanggil langsung dari call saat ini. **Berubah pada
  setiap external call** — bisa EOA atau alamat kontrak.

## 2. Konsep inti (yang bisa dijelaskan ulang — Mahir)

1. **Owner = slot 0.** Mengubah owner berarti `SSTORE` slot 0; membaca
   owner berarti `SLOAD` slot 0. Siapa pun yang bisa memicu `SSTORE`
   slot 0 lewat `changeOwner` menguasai kontrak.
2. **`tx.origin` menjawab "siapa yang memulai transaksi", bukan "siapa
   yang memanggil fungsiku".** Cek `require(tx.origin == owner)` tidak
   bisa membedakan "owner memanggil langsung" dari "owner dipancing
   memanggil kontrak jahat yang meneruskan panggilan".
3. **Lolos cek ≠ takeover.** Argumen `_owner` yang ditulis ke slot 0
   ikut menentukan hasil — buktinya Skenario B2 (no-op).
4. **Patch yang benar: `require(msg.sender == owner)`** (+ `onlyOwner`,
   idealnya `Ownable2Step`). Kontrak perantara **tidak bisa** mengakali
   patch ini: `msg.sender` di dalam `changeOwner` selalu alamat kontrak
   perantara itu sendiri, dan alamat itu tidak pernah `== owner` (owner
   adalah EOA). Satu-satunya cara lolos adalah memanggil langsung dari
   EOA owner — persis yang diinginkan.
5. **Harga patch yang benar:** owner yang memakai kontrak perantara /
   smart-contract wallet untuk memanggil `changeOwner` juga ditolak —
   itu harga yang benar, bukan bug.

## 3. Prasyarat

- Ronde 1 (EVM/storage, `msg.sender`, CEI, `onlyOwner`) + ronde 2
  (`tx.origin` konstan, `msg.sender` berubah, satu perantara cukup).
- Memahami call frame: setiap external call = frame baru dengan
  `msg.sender` baru, `tx.origin` sama.
- Tidak butuh: private key, wallet, dana kripto, akses mainnet/testnet,
  akun Ethernaut.

## 4. Lab nyata — `lab-06/`

File baru ronde 3: [lab-06/simulate_telephone_r3.py](sandbox:/workspace/brio-belajar/bounty-security/2026-11-22/lab-06/simulate_telephone_r3.py),
[lab-06/simulate-telephone-ronde3-output.txt](sandbox:/workspace/brio-belajar/bounty-security/2026-11-22/lab-06/simulate-telephone-ronde3-output.txt).
File ronde 2 (`Telephone.sol`, `Attacker.sol`, `simulate_telephone.py`)
**tidak diubah** — `Attacker.sol` dipakai apa adanya.

### 4.1 Batasan jujur soal toolchain (dicek ulang 2026-11-22)

**`solc` dan `forge` TIDAK tersedia di VM ini** (`which forge solc`
kosong; hanya `python3` 3.12.3). Ethernaut butuh browser + wallet, tidak
dipakai. Kontrak **belum dikompilasi / belum dieksekusi di EVM**; PoC-nya
adalah **simulasi Python atas logika kontrak** — `simulate_telephone_r3.py`
memodelkan semantik EVM baris demi baris: `tx.origin` konstan,
`msg.sender` berubah tiap external call, storage slot 0 untuk `owner`,
dan call frame per external call. Ini bukti atas LOGIKA, bukan atas
bytecode. Langkah lanjutan bila ada toolchain: `solc` + Foundry test
(`forge test`, `cast storage` untuk membaca slot 0 sungguhan) di fork
lokal, tanpa menyentuh jaringan apa pun.

### 4.2 "Deploy" di lab (simulasi)

Deploy = instansiasi dengan alamat fiktif + constructor
`owner = msg.sender` (deployer = EOA owner) yang melakukan
`SSTORE slot 0 := 0xOWNER...a1`:

- `TelephoneVariant` di `0xTELEPHONE_VAR...d5` (varian kuis)
- `Telephone` di `0xTELEPHONE...d4` (asli Ethernaut)
- `TelephoneFixed` di `0xTELEPHONE_FIX...d6` (sudah dipatch)
- `Attacker` (`Attacker.sol`) di `0xATTACKER_CT...c3`
- `AttackerQuiz` (forwarder kuis, argumen hardcode alamat penyerang) di `0xATTACKER_Q...c9`

### 4.3 Skenario simulasi (6 skenario, 12 assertion)

| Skenario | Rangkaian | Hasil |
|----------|-----------|-------|
| A — Layout storage | Deploy `TelephoneVariant`; `SLOAD(0)`, `owner()`, `SLOAD(1)` | Slot 0 = owner; `owner() == SLOAD(0)`; slot 1 kosong |
| B — Kuis ronde 3 (utama) | Owner → `AttackerQuiz` → `TelephoneVariant.changeOwner(alamat penyerang)` | **BERHASIL**: slot 0 `0xOWNER...a1` → `0xATTACKER...b2`, terverifikasi via `SLOAD(0)` + `owner()` |
| B2 — Nuansa `Attacker.sol` literal | Owner → `Attacker.sol attack()` → varian | Cek lolos, tapi `owner := owner` (no-op); owner tetap |
| B3 — Replay Telephone asli | EOA penyerang → `Attacker.sol` → `Telephone.changeOwner` | **BERHASIL**: slot 0 → penyerang, tanpa interaksi korban |
| C — Patch | `TelephoneFixed`: C1 via perantara, C2 penyerang langsung, C3 owner sah langsung | C1 + C2 REVERT (slot 0 tetap); C3 lolos, slot 0 → owner baru |
| D — Kontrol negatif varian | Penyerang panggil `changeOwner` varian langsung | REVERT — varian butuh satu klik korban |

### 4.4 Frame debugger — tabel rantai panggilan Skenario B (kuis, diperluas dari ronde 2)

Snapshot stack saat `changeOwner` aktif (dari output asli):

| # | frame | `tx.origin` | `msg.sender` |
|---|-------|-------------|--------------|
| 1 | `AttackerQuiz.attack(_telephone)` | `0xOWNER...a1` | `0xOWNER...a1` |
| 2 | `TelephoneVariant.changeOwner(_owner)` | `0xOWNER...a1` | `0xATTACKER_Q...c9` |

`tx.origin` sama di kedua frame (`0xOWNER...a1`); `msg.sender` berubah
dari owner (frame 1) menjadi alamat kontrak penyerang (frame 2). Cek
`require(tx.origin == owner)` di frame 2 membandingkan `tx.origin`
(frame 1, owner) dengan slot 0 (owner) — lolos — padahal pemanggil
langsung di frame 2 adalah kontrak penyerang. Tabel yang sama untuk
Skenario B3 (Telephone asli, penanda tangan = penyerang):

| # | frame | `tx.origin` | `msg.sender` |
|---|-------|-------------|--------------|
| 1 | `Attacker.attack(_telephone)` | `0xATTACKER...b2` | `0xATTACKER...b2` |
| 2 | `Telephone.changeOwner(_owner)` | `0xATTACKER...b2` | `0xATTACKER_CT...c3` |

Di sini cek asli `tx.origin != msg.sender` di frame 2 = True
(`0xATTACKER...b2 != 0xATTACKER_CT...c3`) → slot 0 ditulis penyerang.

### 4.5 Output asli simulasi (`python3 simulate_telephone_r3.py`, exit 0, 12/12 assertion lolos)

```
SKENARIO A — DEPLOY + LAYOUT STORAGE: slot 0 = owner
  [deploy] TelephoneVariant di 0xTELEPHONE_VAR...d5; constructor: owner = msg.sender = 0xOWNER...a1
      [SSTORE] TelephoneVariant@0xTELEPHONE_VAR...d5 slot 0 := 0xOWNER...a1
      [SLOAD]  TelephoneVariant@0xTELEPHONE_VAR...d5 slot 0 -> 0xOWNER...a1
  HASIL: SLOAD(0) = 0xOWNER...a1; owner() = 0xOWNER...a1 — SAMA.
  => TERBUKTI: owner tinggal di storage slot 0; owner() hanyalah pembacaan slot 0.

SKENARIO B — KUIS RONDE 3 (UTAMA): owner -> AttackerQuiz -> TelephoneVariant.changeOwner(alamat penyerang)
    [frame #1] AttackerQuiz.attack(_telephone)
      tx.origin = 0xOWNER...a1 | msg.sender = 0xOWNER...a1
    [frame #2] TelephoneVariant.changeOwner(_owner)
      tx.origin = 0xOWNER...a1 | msg.sender = 0xATTACKER_Q...c9
      cek: require(tx.origin (0xOWNER...a1) == owner (0xOWNER...a1)) ? True
      [SSTORE] TelephoneVariant@0xTELEPHONE_VAR...d5 slot 0 := 0xATTACKER...b2
  Verifikasi 1 — baca storage slot 0 langsung: SLOAD(0) = 0xATTACKER...b2
  Verifikasi 2 — panggil owner(): owner() = 0xATTACKER...b2
  HASIL: owner = 0xATTACKER...b2 (berubah? True)
  => TERBUKTI (jawaban kuis: opsi 1): SERANGAN BERHASIL.

SKENARIO B2 — NUANSA: owner -> Attacker.sol LITERAL -> TelephoneVariant
      cek: require(tx.origin (0xOWNER...a1) == owner (0xOWNER...a1)) ? True
      [SSTORE] TelephoneVariant@0xTELEPHONE_VAR...d5 slot 0 := 0xOWNER...a1
  HASIL: cek LOLOS, TAPI owner tetap — _owner yang ditulis adalah msg.sender di attack(), yaitu owner sendiri (no-op).

SKENARIO C — PATCH: require(msg.sender == owner)
  C1 — serangan kuis yang sama (owner -> AttackerQuiz -> TelephoneFixed):
      cek: require(msg.sender (0xATTACKER_Q...c9) == owner (0xOWNER...a1)) ? False
      -> REVERT: msg.sender bukan owner; owner tetap 0xOWNER...a1
  C2 — penyerang panggil changeOwner LANGSUNG: REVERT, SLOAD(0) tetap 0xOWNER...a1.
  C3 — owner sah ganti owner langsung: LOLOS, SLOAD(0) -> 0xOWNER_BARU...e5.
  => TERBUKTI: patch menutup serangan via perantara MAUPUN langsung.

SKENARIO D — KONTROL NEGATIF VARIAN: penyerang panggil changeOwner varian LANGSUNG
      cek: require(tx.origin (0xATTACKER...b2) == owner (0xOWNER...a1)) ? False
      -> REVERT: tx.origin bukan owner; owner tetap 0xOWNER...a1
  => TERBUKTI: varian tx.origin == owner HANYA jatuh bila owner dipancing memanggil kontrak penyerang dulu.

SEMUA SKENARIO RONDE 3 SELESAI — 12/12 assertion lolos.
```

Output lengkap tersimpan di `lab-06/simulate-telephone-ronde3-output.txt`.

### 4.6 Langkah reproduksi persis (untuk laporan bounty / pengulangan lab)

1. `cd ~/workspace/brio-belajar/bounty-security/2026-11-22/lab-06`
2. `python3 simulate_telephone_r3.py` (exit 0; 12/12 assertion lolos).
3. Periksa Skenario B: `SLOAD(0)` berubah `0xOWNER...a1` →
   `0xATTACKER...b2` dan `owner()` mengembalikan nilai yang sama.
4. Periksa Skenario C: `SLOAD(0)` tetap `0xOWNER...a1` pada C1/C2.
5. Bila ada toolchain EVM: kompilasi `Telephone.sol` + `Attacker.sol`
   dengan `solc`, `forge test` dengan forwarder yang sama, dan
   `cast storage <alamat> 0` untuk membaca slot 0 sungguhan — di fork
   lokal, tanpa jaringan.

### 4.7 PoC singkat (untuk laporan bounty)

> **Judul:** `tx.origin` used for authorization in `changeOwner` allows
> ownership takeover via a phishing intermediary contract.
> **Langkah:** (1) Deploy forwarder satu fungsi yang memanggil
> `changeOwner(alamat penyerang)`. (2) Bujuk owner memanggil forwarder
> itu satu kali (mis. tombol "klaim hadiah" di dApp palsu). (3)
> `owner()` / `SLOAD(0)` kini mengembalikan alamat penyerang.
> **End-effect:** kepemilikan penuh kontrak berpindah tanpa private key
> owner. **Bukti:** simulasi lokal `simulate_telephone_r3.py` Skenario
> B (12/12 assertion lolos); di EVM, Foundry test yang sama adalah PoC
> yang bisa direproduksi. **Fix:** `require(msg.sender == owner)` /
> `onlyOwner` (Skenario C membuktikan fix menutup jalur perantara dan
> langsung); idealnya `Ownable2Step`.

### 4.8 Patch (kode)

```solidity
// SEBELUM (rentan, varian kuis ronde 3):
function changeOwner(address _owner) public {
    require(tx.origin == owner, "bukan owner");
    owner = _owner;
}

// SESUDAH (diperbaiki):
function changeOwner(address _owner) public {
    require(msg.sender == owner, "bukan owner");
    require(_owner != address(0), "owner nol");
    owner = _owner;
}
// Lebih baik lagi: OpenZeppelin Ownable2Step (transfer + accept),
// supaya owner tidak bisa terkunci karena salah ketik alamat.
```

### 4.9 Mengapa patch tidak bisa diakali kontrak perantara

Setelah patch, yang diperiksa adalah `msg.sender` **di dalam**
`changeOwner` — yaitu alamat yang melakukan external call ke
`changeOwner`. Bila penyerang memakai kontrak perantara apa pun (satu
lapis, sepuluh lapis, forwarder, proxy, dApp palsu), `msg.sender` di
frame `changeOwner` selalu alamat kontrak terakhir dalam rantai — bukan
EOA owner. Alamat kontrak itu tidak pernah `== owner`, karena `owner`
adalah EOA yang disimpan di slot 0. Tidak ada cara bagi kontrak
perantara untuk "meminjam" `msg.sender` EOA owner: `msg.sender` selalu
diisi EVM dengan pemanggil langsung, dan penyerang tidak bisa
memalsukannya. Satu-satunya frame yang lolos adalah panggilan langsung
dari EOA owner sendiri (Skenario C3). Satu-satunya pengecualian yang
sah: owner memakai smart-contract wallet — wallet itu juga akan ditolak,
dan itu harga yang benar (otorisasi berdasarkan pemanggil langsung).

## 5. Dampak realistis bila pola ini ada di kontrak nyata yang in-scope

- **Takeover owner = Critical (Immunefi V2.3).** Owner biasanya memegang
  `withdrawAll`, `pause`, `setFee`, upgrade (proxy admin), atau pencetakan
  token — sekali slot 0 berpindah, seluruh dana dan parameter kontrak
  berada di tangan penyerang.
- **Prasyarat penyerang: satu klik korban** (varian kuis) — lebih murah
  dari phishing biasa, karena korban tidak menandatangani transfer apa
  pun ke kontrak korban; ia hanya memanggil satu fungsi di kontrak
  penyerang ("klaim hadiah", "minta tanda tangan", dApp palsu). Pada
  Telephone asli prasyaratnya bahkan nol (tanpa interaksi korban).
- **Kenapa pola ini lolos dari pengujian biasa:** pengujian dengan EOA
  langsung (Skenario D) justru menunjukkan fungsi "aman" (revert) — sama
  seperti Skenario A ronde 2. Bug ini hanya muncul bila pengujian
  mencakup panggilan lewat kontrak perantara.
- **Batasan scope:** temuan seperti ini hanya boleh dilaporkan pada
  program yang asetnya in-scope dan mengizinkan (Immunefi: testing hanya
  di local-fork, dilarang menguji kontrak yang ter-deploy di mainnet /
  testnet publik). Di luar itu, hanya lab/fork lokal milik sendiri.

## 6. Bagaimana triager memvalidasi temuan seperti ini

1. **Reproduksibilitas dulu.** PoC harus berjalan (di Immunefi: di mainnet
   fork dekat blok submit) dan menunjukkan end-effect pada aset in-scope —
   di sini `owner()` / `SLOAD(0)` berubah. "Explanations and statements
   are not accepted as PoC and code is required."
2. **Cek prasyarat realistis.** Varian kuis butuh satu klik korban —
   triager menilai apakah umpan itu realistis (dApp palsu, tombol klaim)
   dan apakah program menghitung phishing sebagai prasyarat yang
   menurunkan severity atau tidak.
3. **Cek severity terhadap matriks V2.3.** Takeover owner / pencurian
   langsung dana pengguna = Critical; besarnya dana yang berisiko saat
   submit ikut menentukan.
4. **Cek duplikat dan kelayakan.** Apakah `tx.origin` benar-benar dipakai
   di production saat submit, dan apakah temuan sudah dilaporkan orang lain?
5. **Perbaikan yang disarankan ikut dinilai.** Laporan yang baik menyertakan
   fix konkret (`msg.sender == owner` / `onlyOwner`, plus `Ownable2Step`)
   dan menunjukkan fix itu menutup **kedua** jalur (perantara dan
   langsung) — seperti Skenario C di lab ini, lengkap dengan bukti slot 0
   tidak berubah.

## 7. Kuis Space (terverifikasi lewat simulasi)

**Pertanyaan:** Di Ethernaut Telephone, `changeOwner()` hanya memeriksa
`require(tx.origin == owner)`. Pemilik sah tanpa sengaja memanggil
kontrak penyerangmu, lalu kontrak penyerangmu memanggil
`changeOwner(alamat penyerang)`. Apa yang terjadi dan mengapa?

- 0 = (pengecoh — tidak dipakai di verifikasi ini)
- **1 = Serangan BERHASIL, karena `tx.origin` tetap pemilik asli
  sepanjang rantai panggilan, sehingga pemeriksaan
  `tx.origin == owner` lolos meski `msg.sender` adalah kontrak
  penyerang.**
- 2 = (pengecoh)
- 3 = (pengecoh)

**Jawaban benar: opsi 1 — serangan BERHASIL.**

**Verifikasi:** Skenario B `simulate_telephone_r3.py` memodelkan persis
rangkaian ini — owner (EOA) memanggil `AttackerQuiz.attack()`, forwarder
memanggil `TelephoneVariant.changeOwner(alamat penyerang)`: di dalam
`changeOwner`, `tx.origin = 0xOWNER...a1` (tetap owner) sedangkan
`msg.sender = 0xATTACKER_Q...c9` (kontrak penyerang),
`require(tx.origin == owner)` lolos, dan `SSTORE` slot 0 menulis
`0xATTACKER...b2`; verifikasi ganda — `SLOAD(0)` dan `owner()` — sama-sama
mengembalikan alamat penyerang. 12/12 assertion lolos, exit 0.

**Catatan kejujuran:** bentuk `require(tx.origin == owner)` adalah
**varian kuis**, bukan kode asli Ethernaut (`tx.origin != msg.sender` —
dimodelkan terpisah di Skenario B3, yang juga jatuh). Kedua bentuk gagal
karena akar yang sama.

## 8. Jurnal — laporan ronde 3 (10 baris)

1. Akar masalah: `changeOwner` memakai `tx.origin` untuk otorisasi, padahal `tx.origin` adalah penanda tangan awal transaksi yang konstan sepanjang rantai call, bukan identitas pemanggil langsung.
2. Jejak frame 1 — owner memanggil `AttackerQuiz.attack()`: `tx.origin = 0xOWNER...a1`, `msg.sender = 0xOWNER...a1` (EOA memanggil kontraknya sendiri).
3. Jejak frame 2 — `AttackerQuiz` memanggil `TelephoneVariant.changeOwner(alamat penyerang)`: `tx.origin` tetap `0xOWNER...a1`, `msg.sender` berubah menjadi `0xATTACKER_Q...c9` (alamat kontrak penyerang).
4. Di frame 2, `require(tx.origin == owner)` lolos karena `tx.origin` masih owner, lalu `SSTORE` slot 0 menulis owner baru `0xATTACKER...b2` — takeover terverifikasi ganda lewat `SLOAD(0)` dan `owner()`.
5. Langkah reproduksi persis: `cd lab-06 && python3 simulate_telephone_r3.py` (exit 0, 12/12 assertion lolos); baca Skenario B untuk serangan dan Skenario C untuk patch.
6. Nuansa yang saya temukan: `Attacker.sol` literal yang dipanggil owner hanya no-op (`owner := owner`) karena argumennya `msg.sender` = owner — penyerang sungguhan harus meng-hardcode alamatnya sendiri.
7. Dampak di program nyata yang in-scope: takeover owner = Critical (Immunefi V2.3) — sekali slot 0 berpindah, `withdrawAll`/`pause`/`setFee`/upgrade kontrak jatuh ke penyerang, hanya dengan satu klik korban di dApp palsu.
8. Perbaikan yang benar: ganti cek menjadi `require(msg.sender == owner)` (atau `onlyOwner`, idealnya `Ownable2Step` untuk transfer kepemilikan dua langkah).
9. Perbaikan itu tidak bisa diakali kontrak perantara karena `msg.sender` di dalam `changeOwner` selalu alamat kontrak terakhir dalam rantai, yang tidak pernah `== owner` (owner adalah EOA) — EVM yang mengisi `msg.sender`, penyerang tidak bisa memalsukannya.
10. Yang belum dilakukan (jujur): kontrak belum dikompilasi/dieksekusi di EVM karena `solc`/`forge` tidak tersedia dan Ethernaut tidak dimainkan di browser/wallet — bukti berupa simulasi Python atas logika yang sama persis, dengan langkah Foundry (`forge test` + `cast storage … 0`) sebagai kelanjutan.

---

## 9. Hasil lab — yang terbukti (ringkasan)

| Klaim | Bukti |
|---|---|
| `owner` tinggal di storage slot 0; `owner() == SLOAD(0)` | Skenario A: `SLOAD(0) = owner() = 0xOWNER...a1`, slot 1 kosong |
| Kuis ronde 3: serangan BERHASIL (opsi 1) | Skenario B: slot 0 → penyerang, terverifikasi via `SLOAD(0)` + `owner()` |
| `tx.origin` konstan, `msg.sender` berubah tiap frame | Tabel frame debugger Skenario B/B3 per frame |
| `Attacker.sol` literal yang dipanggil owner = no-op | Skenario B2: cek lolos, slot 0 tetap owner |
| Telephone asli juga jatuh via satu perantara | Skenario B3: slot 0 → penyerang, tanpa interaksi korban |
| Patch `msg.sender == owner` menutup semua jalur | Skenario C1 (via perantara) + C2 (langsung) REVERT; C3 owner sah lolos |
| Varian butuh satu klik korban | Skenario D: penyerang langsung di-revert |
| 12/12 assertion lolos, exit 0 | Output `simulate_telephone_r3.py` di atas |

## 10. Status akhir lesson 6

- **Ronde 1:** Fallback + reentrancy + `msg.sender` — selesai.
- **Ronde 2:** `tx.origin` vs `msg.sender`, Telephone asli + varian Vault — selesai.
- **Ronde 3:** Storage slot 0 + frame debugger + owner-memanggil-penyerang + kuis varian terverifikasi — **selesai, Mahir.**
- **Kalimat yang akan saya ingat:** "`tx.origin` menjawab siapa yang memulai transaksi — bukan siapa yang memanggil fungsimu. Dan `owner()` hanyalah pembacaan slot 0: siapa pun yang bisa menulis slot itu, dialah pemiliknya."
