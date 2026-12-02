#!/usr/bin/env python3
"""
quiz_verify.py — Verifikasi KUIS Lesson 7 Ronde 3 (Bounty-Security Hari-1).

Skenario kuis: di HTTP History ada POST /api/profile saat mengubah nama
pengguna; respons 200 menampilkan data profil; di Repeater, ubah parameter
role dari "user" menjadi "admin" -> respons berubah menampilkan panel
admin, tapi belum yakin apakah bug nyata atau hanya perubahan tampilan.

Jawaban benar: opsi 1 — ulangi di Repeater dengan nilai role lain (nilai
asli "user" dan nilai tidak valid), bandingkan responsnya, periksa apakah
perubahan benar-benar memengaruhi otorisasi di server, lalu simpan
pasangan request/response itu sebagai bukti reproduksi.

File ini MELAKUKAN persis opsi 1 terhadap lab lokal
(http://127.0.0.1:8767 — lab-03/app_r3.py, POST /api/profile +
GET /api/admin), dengan sesi yang sama (Cookie: session=wiener):
  1. role="user" (nilai ASLI)     -> profil biasa, tanpa panel admin
  2. role="admin" (nilai UJI)     -> panel admin MUNCUL di respons profil
  3. role="superuser" (TIDAK VALID) -> "Role tidak dikenal", tanpa panel
  4. GET /api/admin (cek OTORISASI SERVER) -> 403 (role server-side tetap
     "user": perubahan role di request TIDAK memengaruhi otorisasi)
  5. Ulangi #2 (role="admin")     -> panel muncul lagi (reproduksibel),
     dan GET /api/admin tetap 403 (otorisasi tetap tidak berubah)

Kesimpulan yang dibuktikan: panel admin di respons profil adalah
PERUBAHAN TAMPILAN SAJA — bukan bukti privilege escalation. Tanpa
langkah 4 (cek otorisasi server), laporan "role=admin -> panel admin"
bisa ditolak triager sebagai temuan tampilan (cosmetic). Dengan langkah
1-5, bukti reproduksi lengkap dan kesimpulannya jujur.

Target HANYA 127.0.0.1:8767. TIDAK ADA request ke host lain.
Cara pakai (app_r3.py harus jalan di 8767):
  python3 quiz_verify.py [--tee quiz-verify-output.txt]
"""
import argparse
import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8767"
SESSION = "session=wiener"

_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def post_profile(role, name="wiener"):
    data = json.dumps({"name": name, "role": role}).encode()
    req = urllib.request.Request(
        BASE + "/api/profile", data=data,
        headers={"Content-Type": "application/json", "Cookie": SESSION},
        method="POST")
    try:
        with _OPENER.open(req, timeout=10) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def get_admin():
    req = urllib.request.Request(
        BASE + "/api/admin", headers={"Cookie": SESSION})
    try:
        with _OPENER.open(req, timeout=10) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description="Verifikasi kuis Lesson 7 Ronde 3 (lab lokal saja)")
    ap.add_argument("--tee", help="tulis output juga ke file ini")
    args = ap.parse_args()
    out = open(args.tee, "w") if args.tee else None

    def emit(s=""):
        print(s)
        if out:
            out.write(s + "\n")

    emit("=" * 72)
    emit("KUIS Lesson 7 Ronde 3 — verifikasi opsi 1 di lab lokal")
    emit("Target HANYA http://127.0.0.1:8767 (POST /api/profile, GET /api/admin)")
    emit("Sesi yang sama di semua request: Cookie: session=wiener")
    emit("=" * 72)

    steps = []
    # 1. Nilai asli.
    s, b = post_profile("user")
    panel = "Panel Admin" in b
    steps.append(("1. role=user (ASLI)", "POST /api/profile", s, len(b), panel))
    emit(f"\n--- 1. role=user (nilai ASLI) ---")
    emit(f"POST /api/profile {{\"name\":\"wiener\",\"role\":\"user\"}}")
    emit(f"-> {s} | panjang: {len(b)} karakter | Panel Admin: "
         f"{'MUNCUL' if panel else 'tidak ada'} (profil biasa)")
    assert s == 200 and not panel
    # 2. Nilai uji.
    s, b = post_profile("admin")
    panel = "Panel Admin" in b
    steps.append(("2. role=admin (UJI)", "POST /api/profile", s, len(b), panel))
    emit(f"\n--- 2. role=admin (nilai UJI) ---")
    emit(f"POST /api/profile {{\"name\":\"wiener\",\"role\":\"admin\"}}")
    emit(f"-> {s} | panjang: {len(b)} karakter | Panel Admin: "
         f"{'MUNCUL' if panel else 'tidak ada'}")
    assert s == 200 and panel
    # 3. Nilai tidak valid.
    s, b = post_profile("superuser")
    panel = "Panel Admin" in b
    steps.append(("3. role=superuser (TIDAK VALID)", "POST /api/profile", s, len(b), panel))
    emit(f"\n--- 3. role=superuser (nilai TIDAK VALID) ---")
    emit(f"POST /api/profile {{\"name\":\"wiener\",\"role\":\"superuser\"}}")
    emit(f"-> {s} | panjang: {len(b)} karakter | Panel Admin: "
         f"{'MUNCUL' if panel else 'tidak ada'} | teks: 'Role tidak dikenal'")
    assert s == 200 and not panel and "Role tidak dikenal" in b
    # 4. Cek otorisasi server (langkah kunci opsi 1).
    s, b = get_admin()
    steps.append(("4. GET /api/admin (CEK OTORISASI)", "GET /api/admin", s, len(b), False))
    emit(f"\n--- 4. GET /api/admin (cek OTORISASI SERVER, sesi yang sama) ---")
    emit(f"GET /api/admin   [Cookie: session=wiener]")
    emit(f"-> {s} | panjang: {len(b)} karakter | isi: '403 — akses admin ditolak "
         f"(role server-side: user)'")
    assert s == 403 and "role server-side: user" in b
    # 5. Ulangi nilai uji (reproduksibilitas) + cek otorisasi lagi.
    s, b = post_profile("admin")
    panel = "Panel Admin" in b
    steps.append(("5. role=admin (ULANG)", "POST /api/profile", s, len(b), panel))
    emit(f"\n--- 5. role=admin (ULANGI — reproduksibilitas) ---")
    emit(f"POST /api/profile {{\"name\":\"wiener\",\"role\":\"admin\"}} (kedua kali)")
    emit(f"-> {s} | panjang: {len(b)} karakter | Panel Admin: "
         f"{'MUNCUL' if panel else 'tidak ada'} (konsisten dengan langkah 2)")
    assert s == 200 and panel
    s, b = get_admin()
    emit(f"GET /api/admin lagi -> {s} (otorisasi tetap ditolak)")
    assert s == 403

    emit("\n" + "-" * 72)
    emit("TABEL PERBANDINGAN (prosedur opsi 1)")
    emit(f"{'Langkah':<32} {'Status':<7} {'Panjang (kar.)':<8} Panel Admin")
    for label, _, st, ln, pn in steps:
        emit(f"{label:<32} {st:<7} {ln:<8} {'MUNCUL' if pn else 'tidak ada'}")
    emit("\nKESIMPULAN (verifikasi opsi 1):")
    emit("  - role=admin MENGUBAH TAMPILAN (panel muncul, langkah 2 & 5 konsisten),")
    emit("    TAPI otorisasi server TIDAK BERUBAH (GET /api/admin tetap 403,")
    emit("    role server-side tetap 'user' — langkah 4).")
    emit("  - Nilai tidak valid (langkah 3) membuktikan server membedakan")
    emit("    nilai: bukan 'apa pun yang dikirim selalu menampilkan panel'.")
    emit("  - Jadi temuan ini BUKAN privilege escalation di lab ini — hanya")
    emit("    perubahan tampilan. Laporan yang hanya menulis 'role=admin ->")
    emit("    panel admin muncul' TANPA langkah 4 akan menyesatkan triager.")
    emit("  - Prosedur yang benar (opsi 1): nilai asli + nilai tidak valid")
    emit("    + cek otorisasi server + simpan pasangan request/response.")
    emit("=" * 72)
    if out:
        out.close()


if __name__ == "__main__":
    main()
