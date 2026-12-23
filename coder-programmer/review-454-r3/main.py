# 454 API Design dan Versioning (review ronde 3): migrasi API reservasi klinik.
# Dokumen Markdown dihasilkan sebagai berkas nyata di folder ini.
from pathlib import Path
klasifikasi = [
 ("(a) patient_name -> patient:{fullName}", "BREAKING",
  "klien lama membaca field datar; struktur bersarang membuat parsing gagal/kosong"),
 ("(b) appt_time '12/01/2026 09:00' -> ISO 8601 + zona waktu", "BREAKING",
  "parser lama mengharapkan format lama; ambiguitas tanggal juga berubah makna"),
 ("(c) tambah teleconsultationUrl opsional", "ADITIF/AMAN",
  "klien lama mengabaikan field tak dikenal (umumnya); pastikan tidak wajib"),
 ("(d) status baru WAITLISTED", "BERISIKO tergantung klien",
  "switch tanpa default bisa crash; petakan ke status lama untuk v1, rilis bertahap"),
 ("(e) clinicId opsional -> wajib", "BREAKING",
  "request lama tanpa clinicId yang dulu sukses kini 422"),
 ("(f) pagination offset -> cursor", "BREAKING bila menggantikan",
  "klien lama mengirim page=; sediakan cursor aditif di v2, offset tetap di v1"),
]
for usul, kelas, alasan in klasifikasi:
    print(f"{usul}\n  {kelas}: {alasan}")
assert len(klasifikasi) == 6

kontrak_v2 = {
 "jadwal": "GET /v2/doctors/{doctorId}/schedule?date=2026-01-12&cursor=...&limit=20",
 "reservasi": "POST /v2/appointments {patient:{fullName}, doctorId, clinicId, startsAt ISO8601}",
 "mengapa_cursor": "jadwal cepat berubah; offset bergeser saat slot baru masuk/dibatalkan, cursor stabil",
 "sukses": {"data": [{"id": 7, "startsAt": "2026-01-12T09:00:00+07:00", "status": "CONFIRMED"}],
            "pagination": {"nextCursor": "eyJpZCI6N30", "hasMore": True}},
 "error_422": {"code": "VALIDATION_ERROR", "message": "clinicId wajib diisi",
               "details": [{"field": "clinicId", "issue": "required"}], "requestId": "req_9f2"},
}
koeksistensi = [
 "Adapter v1<->v2: patient_name dipetakan dari patient.fullName; appt_time diformat dari startsAt untuk v1 saja.",
 "WAITLISTED untuk klien v1 dipetakan ke PENDING (atau disembunyikan) sampai klien menangani nilai tak dikenal.",
 "Header v1: Deprecation: true + Sunset; pantau request per versi klien (app pasien, dashboard, mitra).",
 "Syarat objektif matikan v1: trafik v1 <1% selama 30 hari DAN mitra eksternal terkonfirmasi migrasi; selain itu perpanjang.",
]
contract_tests = [
 "CT1 klien v1: GET jadwal lama + POST booking lama tetap 200 dengan field lama.",
 "CT2 klien v2: respons memakai patient.fullName, startsAt ISO8601, cursor pagination.",
 "CT3 error validasi v1 dan v2 selalu {code,message,details,requestId} + status HTTP konsisten.",
]
md = ["# Migrasi API Reservasi Klinik v1 -> v2\n", "## Klasifikasi usulan"]
md += [f"- {u}: **{k}** — {a}" for u, k, a in klasifikasi]
md += ["\n## Kontrak v2"] + [f"- {k}: {v}" for k, v in kontrak_v2.items()]
md += ["\n## Koeksistensi"] + [f"- {x}" for x in koeksistensi]
md += ["\n## Contract test"] + [f"- {x}" for x in contract_tests]
Path(__file__).with_name("MIGRASI-API-KLINIK.md").write_text("\n".join(md) + "\n")
print("dokumen ditulis: MIGRASI-API-KLINIK.md")
for x in koeksistensi + contract_tests: print("-", x)
assert kontrak_v2["error_422"]["requestId"] and kontrak_v2["sukses"]["pagination"]["nextCursor"]
print("454 r3 PASS: 6 usulan terklasifikasi, kontrak v2+cursor, koeksistensi, 3 contract test, dokumen Markdown")
