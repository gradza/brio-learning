# Contoh proyek portofolio: pengingat tagihan CLI (lokal, tanpa push).
import json
import sys
from datetime import date
from pathlib import Path

DATA = Path(__file__).with_name("tagihan.json")


def muat():
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []


def tambah(nama, nominal, jatuh_tempo):
    data = muat()
    data.append({"nama": nama, "nominal": int(nominal), "jatuh_tempo": jatuh_tempo})
    DATA.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data[-1]


def daftar(hari_ini=None):
    hari_ini = hari_ini or date.today()
    hasil = []
    for t in sorted(muat(), key=lambda x: x["jatuh_tempo"]):
        sisa = (date.fromisoformat(t["jatuh_tempo"]) - hari_ini).days
        hasil.append({**t, "sisa_hari": sisa})
    return hasil


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "tambah":
        t = tambah(sys.argv[2], sys.argv[3], sys.argv[4])
        print(f"Tersimpan: {t['nama']} Rp{t['nominal']:,} jatuh tempo {t['jatuh_tempo']}")
    else:
        for t in daftar():
            print(f"{t['nama']}  Rp{t['nominal']:,}  {t['jatuh_tempo']}  ({t['sisa_hari']} hari lagi)")
