# 494 AI agents / tool use — agen simulasi dengan 2 alat aman.
# Validasi skema argumen, maks 3 langkah, tolak alat di luar allowlist
# dan argumen berbahaya; loop berhenti aman.
import ast
import operator

MAKS_LANGKAH = 3
OPERATOR_AMAN = {ast.Add: operator.add, ast.Sub: operator.sub,
                 ast.Mult: operator.mul, ast.Div: operator.truediv}


def alat_kalkulator(args):
    # Evaluasi ekspresi aritmetika via AST terbatas (bukan eval()).
    pohon = ast.parse(args["ekspresi"], mode="eval")

    def hitung(node):
        if isinstance(node, ast.Expression):
            return hitung(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATOR_AMAN:
            return OPERATOR_AMAN[type(node.op)](hitung(node.left), hitung(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -hitung(node.operand)
        raise ValueError("ekspresi tidak diizinkan")

    return hitung(pohon)


def alat_hitung_kata(args):
    return len(args["teks"].split())


# Allowlist alat + skema argumen (nama -> tipe wajib).
ALAT = {
    "kalkulator": (alat_kalkulator, {"ekspresi": str}),
    "hitung_kata": (alat_hitung_kata, {"teks": str}),
}
POLA_BERBAHAYA = ("__", "import", "os.", "system", "eval", "exec", "open(", "..", "/")


def validasi(nama_alat, args):
    if nama_alat not in ALAT:
        return f"alat '{nama_alat}' di luar allowlist"
    _, skema = ALAT[nama_alat]
    if set(args) != set(skema):
        return f"argumen harus persis {sorted(skema)}"
    for kunci, tipe in skema.items():
        if not isinstance(args[kunci], tipe):
            return f"argumen {kunci} harus {tipe.__name__}"
        if any(p in args[kunci] for p in POLA_BERBAHAYA):
            return f"argumen {kunci} mengandung pola berbahaya"
    return None


def jalankan_agen(rencana):
    # rencana: daftar (nama_alat, args) dari "model" simulasi.
    hasil, log = [], []
    for langkah, (nama, args) in enumerate(rencana, start=1):
        if langkah > MAKS_LANGKAH:
            log.append(f"langkah {langkah}: DITOLAK melebihi maks {MAKS_LANGKAH} langkah")
            break
        galat = validasi(nama, args)
        if galat:
            log.append(f"langkah {langkah}: {nama} DITOLAK ({galat})")
            hasil.append(None)
            continue
        nilai = ALAT[nama][0](args)
        log.append(f"langkah {langkah}: {nama}({args}) = {nilai}")
        hasil.append(nilai)
    return hasil, log


def main():
    # Rencana sah: 2 alat aman.
    hasil, log = jalankan_agen([
        ("kalkulator", {"ekspresi": "12 * (3 + 4)"}),
        ("hitung_kata", {"teks": "agen memakai alat dengan aman"}),
    ])
    assert hasil == [84, 5], hasil

    # Alat di luar allowlist ditolak.
    hasil, log2 = jalankan_agen([("hapus_berkas", {"path": "/tmp/x"})])
    assert hasil == [None] and "allowlist" in log2[0]

    # Argumen berbahaya ditolak walau alatnya sah.
    for jahat in ("__import__('os').system('id')", "1 + open('/etc/passwd')"):
        hasil, log3 = jalankan_agen([("kalkulator", {"ekspresi": jahat})])
        assert hasil == [None] and "berbahaya" in log3[0], log3

    # Skema salah (tipe / kunci ekstra) ditolak.
    hasil, _ = jalankan_agen([("kalkulator", {"ekspresi": 42})])
    assert hasil == [None]
    hasil, _ = jalankan_agen([("hitung_kata", {"teks": "halo", "extra": 1})])
    assert hasil == [None]

    # Loop berhenti aman pada maks 3 langkah walau rencana lebih panjang.
    rencana_panjang = [("kalkulator", {"ekspresi": f"{i}+1"}) for i in range(10)]
    hasil, log4 = jalankan_agen(rencana_panjang)
    assert hasil == [1, 2, 3] and len(log4) == 4 and "melebihi maks" in log4[-1]

    print("494 AI agents/tool use (agen simulasi, 2 alat aman)")
    for baris in log:
        print(f"  {baris}")
    print(f"  alat luar allowlist: ditolak; argumen berbahaya: ditolak; skema salah: ditolak")
    print(f"  rencana 10 langkah berhenti di {MAKS_LANGKAH} langkah: hasil={hasil}")
    print("OK 494 allowlist + validasi skema + maks 3 langkah, loop berhenti aman")


if __name__ == '__main__':
    main()
