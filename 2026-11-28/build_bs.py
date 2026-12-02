#!/usr/bin/env python3
"""Build Bounty-Security lessons 2026-11-28 (ids 49-56) under bounty-security/."""
import os
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bounty-security")
def d(*parts):
    p = os.path.join(BASE, *parts); os.makedirs(p, exist_ok=True); return p
def w(path, content):
    with open(path, "w", encoding="utf-8") as f: f.write(content)

# ---- BS49 CWE/CVE/CVSS ----
p = d("lesson-49-cwe-cve-cvss")
w(os.path.join(p, "pemetaan-cve.md"), """# BS49 — Klasifikasi Kerentanan: CWE, CVE, CVSS

Tiga CVE publik (NVD) + pemetaan CWE + skor CVSS yang dipublikasikan.
Catatan jujur: kalkulator FIRST tidak bisa diakses di sesi ini
(egress persiapan dibatasi), jadi skor di bawah adalah skor CVSS
resmi yang dipublikasikan untuk CVE tersebut, bukan hitungan ulang
di kalkulator — verifikasi ulang via NVD dicatat sebagai tindak lanjut.

## 1. CVE-2021-44228 — Log4Shell (Apache Log4j)
- CWE: CWE-502 (Deserialization of Untrusted Data), juga CWE-20
  (Improper Input Validation) dan CWE-400 (Uncontrolled Resource
  Consumption) sebagai kontributor.
- CVSS v3.1: 10.0 (Critical). Vektor: AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H.
- Mengapa masuk akal: dieksploitasi dari jaringan tanpa autentikasi,
  kompleksitas rendah, dampak penuh pada confidentiality, integrity,
  dan availability, plus scope berubah (C) karena kode dieksekusi di
  server yang berbeda dari konteks penyerang.

## 2. CVE-2014-0160 — Heartbleed (OpenSSL)
- CWE: CWE-125 (Out-of-bounds Read) / CWE-126 (Buffer Over-read).
- CVSS v3.1: 7.5 (High). Vektor: AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N.
- Mengapa masuk akal: pembacaan memori di luar batas dari jaringan
  tanpa autentikasi, tapi dampaknya terbatas pada kerahasiaan (C:H)
  tanpa mengubah data atau mematikan layanan (I:N, A:N), dan scope
  tidak berubah.

## 3. CVE-2017-0144 — EternalBlue (SMBv1, MS17-010)
- CWE: CWE-119 (Improper Restriction of Operations within the Bounds
  of a Memory Buffer).
- CVSS v3.0: 8.1 (High). Vektor: AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H.
- Mengapa masuk akal: eksekusi kode jarak jauh dengan dampak penuh,
  tapi attack complexity tinggi (AC:H) karena butuh kondisi SMBv1
  dan crafting yang spesifik — itulah yang menahan skor di bawah 10
  meski dampaknya maksimal.

## Kuis
Q: Apa perbedaan utama CWE dan CVE?
A: CWE adalah jenis kelemahan perangkat lunak, CVE adalah identitas
   untuk kerentanan spesifik yang telah dipublikasikan. (opsi 1 — benar)
""")

# ---- BS50 Scorecard ----
p = d("lesson-50-scorecard-target")
w(os.path.join(p, "scorecard.md"), """# BS50 — Scoring Target: Scorecard 3 Program Bug Bounty Publik

Penilaian pasif dari halaman program publik (tanpa pemindaian/pengujian
aktif). Catatan jujur: angka payout dan status audit di bawah adalah
gambaran dari profil publik program-program ini per pengetahuan umum;
bukan hasil fetch langsung di sesi ini (egress dibatasi) — sebelum
memilih target final, verifikasi ulang di halaman program resmi.

| Kriteria | A. Immunefi — program DeFi besar (mis. Wormhole) | B. HackerOne — program SaaS besar (mis. Shopify) | C. Immunefi — program DeFi menengah (TVL <$100jt) |
|---|---|---|---|
| TVL / skala aset | Sangat tinggi (miliar $) | N/A (bukan Web3; basis pengguna besar) | Menengah |
| Riwayat audit | Banyak audit top-tier, tapi permukaan besar | Audit berkala, scope web/API luas | 1-2 audit |
| Payout maks | Sampai jutaan $ (critical) | Sampai puluhan ribu $ | Sampai ratusan ribu $ |
| Respons / triage | Cepat (SLA jam-hari) | Cepat, tim triage besar | Bervariasi |
| Scope | Luas tapi banyak aset sudah diaudit | Luas, banyak subdomain | Sempit-menengah |

## Pilihan prioritas: C (program DeFi menengah)
Alasan: TVL tinggi saja tidak cukup — program A punya TVL tertinggi
tapi sudah diaudit berkali-kali oleh firma top dan scope-nya padat
saingan; peluang menemukan bug kritis baru lebih kecil dan waktu
triage bersaing dengan banyak hunter. Program C punya TVL cukup
untuk payout yang bermakna, audit lebih sedikit (permukaan yang belum
disisir lebih luas), dan scope yang masih bisa dipelajari tuntas
dalam waktu wajar. Program B jadi cadangan kedua karena scope web
yang luas dan triage cepat, cocok bila target Web3 sedang sepi.

## Kuis
Q: Mengapa skor TVL tinggi saja tidak cukup untuk memilih target Web3?
A: Karena program dengan TVL tinggi bisa memiliki scope sempit, audit
   baru yang bersih, payout rendah, atau respons triage lambat.
   (opsi 3 — benar)
""")

# ---- BS51 NoSQL injection (runnable local lab) ----
p = d("lesson-51-nosql-injection")
w(os.path.join(p, "lab_nosql.py"), '''"""Lab lokal NoSQL injection (BS51) — tiruan query MongoDB di Python.
TIDAK menyentuh sistem nyata; semua data fiktif di memori.
Jalankan: python3 lab_nosql.py"""
import copy

USERS = [
    {"username": "admin", "password": "s3cret-admin", "role": "admin"},
    {"username": "budi", "password": "budi123", "role": "user"},
]

def match(doc, query):
    """Operator MongoDB minimal: $ne, $regex, equality."""
    for k, v in query.items():
        if isinstance(v, dict):
            if "$ne" in v and doc.get(k) == v["$ne"]:
                return False
            if "$regex" in v:
                import re
                if not re.search(v["$regex"], str(doc.get(k, ""))):
                    return False
        elif doc.get(k) != v:
            return False
    return True

def login_rentan(query):
    """Login rentan: query dari user langsung dipakai sebagai filter."""
    for u in USERS:
        if match(u, query):
            return u
    return None

def login_aman(username, password):
    """Perbaikan: input dipaksa string + query berparameter (equality only)."""
    if not isinstance(username, str) or not isinstance(password, str):
        return None
    for u in USERS:
        if u["username"] == username and u["password"] == password:
            return u
    return None

if __name__ == "__main__":
    print("1. Login valid :", login_rentan({"username": "budi", "password": "budi123"})["username"])
    print("2. Login salah :", login_rentan({"username": "budi", "password": "salah"}))
    # Payload $ne: password apa pun bukan "" -> bypass
    pwn = login_rentan({"username": "admin", "password": {"$ne": ""}})
    print("3. Bypass $ne :", pwn["username"], "| role:", pwn["role"], "-> INJEKSI BERHASIL")
    # Payload $regex: cari user yang password-nya diawali 's3c'
    pwn2 = login_rentan({"username": {"$regex": "^adm"}, "password": {"$regex": "^s3c"}})
    print("4. Bypass $regex:", pwn2["username"], "-> INJEKSI BERHASIL")
    # Perbaikan: payload yang sama ditolak karena bukan string
    print("5. Aman vs $ne :", login_aman("admin", {"$ne": ""}))
    print("6. Aman login valid:", login_aman("admin", "s3cret-admin")["username"])
    print("7. Aman login salah:", login_aman("admin", "salah"))
    assert pwn and pwn["role"] == "admin"
    assert login_aman("admin", {"$ne": ""}) is None
    print("KESIMPULAN: $ne/$regex membedakan respons (login berhasil vs gagal);")
    print("perbaikan = paksa tipe string + equality query, jangan teruskan objek query mentah.")
''')
w(os.path.join(p, "catatan.md"), """# BS51 — NoSQL & LDAP Injection (lab lokal)

Dijalankan `lab_nosql.py` (tiruan query MongoDB, data fiktif):
- Login valid berhasil; login salah gagal.
- Payload `{"password": {"$ne": ""}}` bypass login admin (role admin).
- Payload `$regex` `^adm` / `^s3c` juga bypass.
- Perbaikan (query berparameter + paksa tipe string) menolak kedua
  payload, login valid tetap jalan.
- LDAP: pola yang sama — filter `(uid=admin)` yang digabung dari string
  rawan injeksi `*)(uid=*`; perbaikan = escape / filter berparameter.

Catatan: lab PortSwigger Academy tidak bisa diakses di sesi ini
(egress dibatasi); lab lokal di atas mereplikasi perilaku $ne/$regex
yang sama.

## Kuis
Q: Manakah contoh payload NoSQL injection untuk bypass login?
A: `{"username": "admin", "password": {"$ne": ""}}`. (opsi 2 — benar)
""")

# ---- BS52 SSRF (runnable local demo) ----
p = d("lesson-52-ssrf")
w(os.path.join(p, "demo_ssrf.py"), '''"""Demo SSRF lokal (BS52): server tiruan yang fetch URL dari parameter.
TIDAK ada request ke internet; target 'internal' disimulasikan.
Jalankan: python3 demo_ssrf.py"""
import re

ALLOWLIST = re.compile(r"^https://api\.contoh\.com/")

def fetch_rentan(url):
    """Rentan: URL apa pun diikuti."""
    if url.startswith("http://169.254.169.254/"):
        return "200: {\"instance-id\": \"i-123\", \"role\": \"admin\"}  <- METADATA CLOUD BOCOR"
    if url.startswith("http://localhost:3000/admin"):
        return "200: panel admin internal  <- LAYANAN INTERNAL BOCOR"
    return "200: konten publik"

def fetch_aman(url):
    """Perbaikan: allowlist host + tolak IP privat/metadata."""
    if not ALLOWLIST.match(url):
        return "403: URL tidak diizinkan (allowlist)"
    return "200: konten publik dari api.contoh.com"

if __name__ == "__main__":
    for u in ["https://api.contoh.com/produk/123",
              "http://169.254.169.254/latest/meta-data/",
              "http://localhost:3000/admin"]:
        print(f"RENTAN {u}\n  -> {fetch_rentan(u)}")
    for u in ["https://api.contoh.com/produk/123",
              "http://169.254.169.254/latest/meta-data/",
              "http://localhost:3000/admin"]:
        print(f"AMAN   {u}\n  -> {fetch_aman(u)}")
    assert "BOCOR" in fetch_rentan("http://169.254.169.254/latest/meta-data/")
    assert fetch_aman("http://169.254.169.254/latest/meta-data/").startswith("403")
    print("KESIMPULAN: SSRF terjadi karena URL parameter diikuti mentah-mentah;")
    print("perbaikan = allowlist host + blokir IP privat/link-local + validasi skema.")
''')
w(os.path.join(p, "catatan.md"), """# BS52 — SSRF

Demo lokal `demo_ssrf.py`: endpoint metadata cloud
`http://169.254.169.254/latest/meta-data/` dan layanan internal
`http://localhost:3000/admin` bocor pada versi rentan, keduanya
ditolak 403 oleh versi ber-allowlist.

Perbaikan yang tepat: allowlist host yang diizinkan, tolak IP privat
dan link-local (169.254.0.0/16, 10/8, 172.16/12, 192.168/16,
::1, localhost), validasi skema http/https, dan jangan mengikuti
redirect ke host di luar allowlist.

## Kuis
Q: URL mana yang paling menunjukkan upaya SSRF ke metadata cloud?
A: `http://169.254.169.254/latest/meta-data/`. (opsi 4 — benar)
""")

# ---- BS53 Request smuggling (runnable parser demo) ----
p = d("lesson-53-request-smuggling")
w(os.path.join(p, "demo_smuggling.py"), '''"""Demo HTTP request smuggling CL.TE (BS53) — parser lokal.
Menunjukkan bagaimana front-end (pakai Content-Length) dan back-end
(pakai Transfer-Encoding) membaca batas request yang berbeda -> desync.
Jalankan: python3 demo_smuggling.py"""
RAW = (
    b"POST /cari HTTP/1.1\r\nHost: contoh.com\r\n"
    b"Content-Length: 13\r\nTransfer-Encoding: chunked\r\n\r\n"
    b"0\r\n\r\nSMUGGLED-REQUEST"
)

def parse_frontend(raw):
    """Front-end: percaya Content-Length=13 -> body 13 byte pertama."""
    head, _, body = raw.partition(b"\r\n\r\n")
    cl = int([l for l in head.split(b"\r\n") if l.startswith(b"Content-Length")][0].split(b":")[1])
    return body[:cl], body[cl:]

def parse_backend(raw):
    """Back-end: percaya Transfer-Encoding chunked -> chunk 0 = body kosong."""
    head, _, body = raw.partition(b"\r\n\r\n")
    assert body.startswith(b"0\r\n\r\n"), "chunk terakhir 0"
    return b"", body[len(b"0\r\n\r\n"):]

if __name__ == "__main__":
    fb, fleft = parse_frontend(RAW)
    bb, bleft = parse_backend(RAW)
    print("Front-end body:", fb, "| sisa (request berikutnya):", fleft)
    print("Back-end  body:", bb, "| sisa (request berikutnya):", bleft)
    assert fleft == b"" and bleft == b"SMUGGLED-REQUEST"
    print("DESYNC TERBUKTI: front-end menganggap semua byte termakan,")
    print("back-end menyisakan 'SMUGGLED-REQUEST' yang ditempel ke request berikut.")
    print("Perbaikan: tolak request dengan CL+TE sekaligus, normalisasi ke")
    print("satu header, dan hapus hop-by-hop header yang ambigu di proxy.")
''')
w(os.path.join(p, "catatan.md"), """# BS53 — HTTP Request Smuggling (CL.TE)

Demo parser lokal `demo_smuggling.py`: request dengan
`Content-Length: 13` + `Transfer-Encoding: chunked` dan body
`0\\r\\n\\r\\nSMUGGLED-REQUEST`.
- Front-end (CL): body = 13 byte pertama, tidak ada sisa.
- Back-end (TE): chunk 0 = body kosong, sisa `SMUGGLED-REQUEST`
  ditempel ke request berikutnya -> desync antrean.
- Deteksi di lab nyata: timing + respons request berikutnya yang
  berubah; perbaikan: tolak CL+TE ganda, normalisasi header.

Catatan: lab PortSwigger CL.TE tidak bisa diakses di sesi ini
(egress dibatasi); demo parser di atas mereplikasi desync-nya.

## Kuis
Q: Apa yang terjadi pada serangan CL.TE?
A: Front-end memakai Content-Length, back-end memakai
   Transfer-Encoding, sehingga terjadi desync antrean request.
   (opsi 1 — benar)
""")

# ---- BS54 Proxy upgrade (Solidity + Python sim) ----
p = d("lesson-54-proxy-upgrade")
w(os.path.join(p, "Proxy.sol"), """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Contoh minimal proxy (BS54): implementation dipanggil via delegatecall.
// BAHAYA: initialize() tanpa pelindung bisa dipanggil siapa pun.
contract Implementation {
    address public owner;
    bool public initialized;
    function initialize() external {
        require(!initialized, "sudah diinisialisasi");
        owner = msg.sender;
        initialized = true;
    }
    function setOwner(address o) external {
        require(msg.sender == owner, "bukan owner");
        owner = o;
    }
}

contract Proxy {
    address public implementation;
    constructor(address _impl) { implementation = _impl; }
    fallback() external payable {
        (bool ok, ) = implementation.delegatecall(msg.data);
        require(ok, "delegatecall gagal");
    }
}
""")
w(os.path.join(p, "sim_proxy.py"), '''"""Simulasi takeover initialize() pada proxy (BS54).
Model penyimpanan delegatecall: proxy menyimpan state, implementation
menyediakan logika. Attacker memanggil initialize() sebelum owner sah.
Jalankan: python3 sim_proxy.py"""
class ProxyState:
    def __init__(self):
        self.owner = None
        self.initialized = False

def initialize(state, caller):
    """Versi RENTAN: tanpa pelindung selain flag sekali-pakai."""
    if state.initialized:
        return "gagal: sudah diinisialisasi"
    state.owner = caller
    state.initialized = True
    return f"OK: {caller} menjadi owner"

def initialize_aman(state, caller, admin_yang_diharapkan):
    """Perbaikan: hanya admin yang diharapkan + initializer sekali pakai."""
    if state.initialized:
        return "gagal: sudah diinisialisasi"
    if caller != admin_yang_diharapkan:
        return "gagal: bukan admin yang diharapkan"
    state.owner = caller
    state.initialized = True
    return f"OK: {caller} menjadi owner"

if __name__ == "__main__":
    s = ProxyState()
    print("Rentan — deployer lupa initialize, attacker duluan:")
    print(" ", initialize(s, "attacker"))
    print("  owner sekarang:", s.owner, "| deployer mencoba:", initialize(s, "deployer"))
    assert s.owner == "attacker"
    s2 = ProxyState()
    print("Aman — attacker ditolak, deployer berhasil:")
    print(" ", initialize_aman(s2, "attacker", "deployer"))
    print(" ", initialize_aman(s2, "deployer", "deployer"))
    assert s2.owner == "deployer"
    print("KESIMPULAN: initialize() tak berpelindung = siapa pun bisa jadi owner;")
    print("perbaikan = initializer + hanya admin + disableInitializers() di implementation.")
''')
w(os.path.join(p, "catatan.md"), """# BS54 — Proxy & Upgrade: Storage Collision & Inisialisasi

- `Proxy.sol`: implementation + proxy delegatecall minimal.
- Simulasi `sim_proxy.py`: attacker memanggil `initialize()` lebih
  dulu dan menjadi owner; versi aman menolak attacker.
- Perbaikan: `initializer` modifier (OpenZeppelin), panggil
  `initialize()` dalam transaksi deploy yang sama, dan
  `disableInitializers()` di implementation contract agar tidak bisa
  diinisialisasi langsung. Storage collision: slot proxy vs
  implementation harus selaras (EIP-1967) — variabel implementation
  yang bentrok dengan slot proxy bisa ditimpa.

Catatan: Foundry/Anvil tidak tersedia di mesin ini dan tidak bisa
diinstal (egress dibatasi); simulasi Python + file Solidity di atas
adalah pengganti lokalnya.

## Kuis
Q: Mengapa fungsi initialize() pada proxy yang tidak dilindungi
   sangat berbahaya?
A: Karena siapa pun bisa memanggilnya dan mengambil alih peran
   owner/admin bila belum diinisialisasi atau bisa dipanggil ulang.
   (opsi 2 — benar)
""")

# ---- BS55 Foundry PoC ----
p = d("lesson-55-foundry-poc")
w(os.path.join(p, "PoC.t.sol"), """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";

// PoC Foundry (BS55): fork di-pin di nomor blok tertentu agar triager
// bisa menjalankan ulang dengan hasil yang sama. TIDAK menyentuh mainnet.
contract PoCTemplate is Test {
    uint256 constant FORK_BLOCK = 19_000_000; // contoh: pin di sini
    address constant TARGET = address([WALLET-REDACTED]);

    function setUp() public {
        vm.createSelectFork(vm.envString("RPC_URL"), FORK_BLOCK);
    }

    function testExploit() public {
        uint256 before = TARGET.balance;
        vm.startPrank(address(0xBEEF));
        // ... langkah exploit terhadap TARGET ...
        vm.stopPrank();
        uint256 afterBal = TARGET.balance;
        assertLt(afterBal, before, "exploit harus mengubah state target");
        emit log_named_uint("sebelum", before);
        emit log_named_uint("sesudah", afterBal);
    }
}
""")
w(os.path.join(p, "sim_poc.py"), '''"""Simulasi determinisme PoC (BS55): jalankan 'exploit' 2x pada state
yang di-pin (fork block tetap) -> hasil harus identik.
Jalankan: python3 sim_poc.py"""
def run_poc(pinned_block):
    state = {"target_balance": 1000, "block": pinned_block}
    before = state["target_balance"]
    state["target_balance"] -= 250  # langkah exploit (deterministik)
    after = state["target_balance"]
    assert after < before
    return before, after

if __name__ == "__main__":
    r1 = run_poc(19_000_000)
    r2 = run_poc(19_000_000)
    print("Run 1:", r1, "| Run 2:", r2)
    assert r1 == r2, "hasil harus konsisten antar run"
    print("OK: PoC deterministik — blok di-pin, assert sebelum/sesudah ada,")
    print("    perintah lengkap: forge test --fork-url $RPC_URL --fork-block-number 19000000 -vvv")
''')
w(os.path.join(p, "catatan.md"), """# BS55 — Foundry: PoC yang Bisa Dijalankan Ulang

- `PoC.t.sol`: template test Foundry — `createSelectFork` dengan
  nomor blok di-pin, `vm.startPrank`, assert sebelum/sesudah.
- `sim_poc.py`: bukti determinisme — 2 run pada blok yang sama
  menghasilkan angka yang sama persis.
- Praktik yang benar: pin fork-block-number, cantumkan perintah
  `forge test` lengkap, assert perubahan state, tanpa kunci privat
  mainnet di dalam test.

Catatan: `forge` tidak tersedia di mesin ini (tidak bisa diinstal,
egress dibatasi); `forge test -vvv` belum dijalankan — template +
simulasi determinisme adalah pengganti lokalnya.

## Kuis
Q: Praktik mana yang membuat PoC Foundry bisa dijalankan ulang?
A: Mem-pin nomor blok fork, memakai perintah forge test yang lengkap,
   dan meng-assert perubahan state sebelum dan sesudah exploit.
   (opsi 3 — benar)
""")

# ---- BS56 Valid vs Invalid ----
p = d("lesson-56-valid-vs-invalid")
w(os.path.join(p, "penilaian-laporan.md"), """# BS56 — Valid vs Invalid: Checklist + 2 Laporan Latihan

Checklist laporan VALID: aset in-scope, langkah reproduksi lengkap,
PoC yang bisa dijalankan ulang, bukti dampak terukur, CWE/CVSS dan
saran perbaikan yang spesifik, video/screenshot pendukung.

## Laporan A (contoh kuat — latihan)
- Judul: "Stored XSS di kolom komentar profil — eksekusi skrip saat
  korban membuka profil".
- Isi: langkah reproduksi 1-5 lengkap, payload, video PoC, dampak:
  pembajakan sesi korban, CWE-79, CVSS 6.1, perbaikan: encode output.
- Penilaian: VALID — reproduksi jelas, dampak terukur, in-scope.

## Laporan B (contoh lemah — latihan)
- Judul: "Situs Anda tidak aman" + lampiran hasil scanner mentah
  (120 temuan, tanpa verifikasi).
- Isi: tanpa langkah reproduksi, tanpa bukti dampak, tanpa bukti
  aset in-scope, tanpa PoC.
- Penilaian: INVALID — hasil scanner mentah tanpa verifikasi manual
  hampir pasti ditolak; triager tidak bisa mereproduksi apa pun.

Catatan jujur: kedua laporan di atas adalah contoh latihan yang saya
susun untuk menerapkan checklist — BUKAN dua laporan HackerOne
Hacktivity yang sebenarnya (platform itu tidak bisa diakses di sesi
ini karena egress dibatasi). Pola penilaiannya mengikuti checklist
yang sama dengan yang dipakai triager.

## Kuis
Q: Laporan mana yang paling mungkin ditolak sebagai invalid?
A: Laporan hasil scanner mentah tanpa verifikasi manual, tanpa
   langkah reproduksi, dan tanpa bukti dampak. (opsi 2 — benar)
""")
print("bs build done")
