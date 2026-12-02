#!/usr/bin/env python3
"""
Pelajaran 6 — Top-Down (Putaran 1), bagian 2: zona H1 + momen M15.
Membaca r1_data_mentah.json (data Binance nyata yang sudah diunduh).
Zona A (supply): $73.500–$74.000 — area konsolidasi 10 hari lalu, ditembus ke
  bawah; kini resistance terdekat di atas harga.
Zona B (supply): $64.500–$65.500 — konsolidasi terakhir sebelum breakdown
  ke $61.2xx; kini resistance terdekat.
Cari momen M15 saat harga menyentuh/mendekati zona, lalu lihat 8 candle
berikutnya (2 jam): lanjut turun (zona menahan) atau tembus naik (zona gagal).
"""
import json

with open("r1_data_mentah.json", encoding="utf-8") as f:
    data = json.load(f)

# tanggal di JSON tersimpan sebagai string; parse ulang
from datetime import datetime
def parse(d):
    return datetime.fromisoformat(d)

m15 = data["m15"]
for c in m15:
    c["t"] = parse(c["t"])

ZONES = [
    ("Zona A — Supply $73.500–$74.000 (eks-konsolidasi, kini resistance)",
     73500, 74000),
    ("Zona B — Supply $64.500–$65.500 (eks-konsolidasi terakhir sebelum breakdown)",
     64500, 65500),
]

print("=" * 76)
print("ZONA H1 (searah bias BEARISH D1) + MOMEN M15")
print("=" * 76)
print(f"\nBias HTF: {data['bias']} | Harga D1 ${data['harga_d1']:,.2f} vs "
      f"EMA200 ${data['ema200_d1']:,.2f}")
print("Zona dipilih SEARAH bias: keduanya zona SUPPLY (untuk cari short, "
      "bukan long).")

momen = []
for nama, lo, hi in ZONES:
    print(f"\n{nama}")
    # cari candle M15 yang high-nya masuk zona (menyentuh dari bawah)
    sentuh = [i for i, c in enumerate(m15)
              if c["l"] <= hi and c["h"] >= lo]
    # kelompokkan sentuhan yang berdekatan (jeda > 8 candle = momen baru)
    groups = []
    for i in sentuh:
        if groups and i - groups[-1][-1] <= 8:
            groups[-1].append(i)
        else:
            groups.append([i])
    print(f"  Disentuh pada {len(groups)} momen terpisah dalam 7 hari terakhir:")
    for g in groups[:4]:
        i0 = g[0]
        c0 = m15[i0]
        # apa yang terjadi 8 candle (2 jam) setelah sentuhan pertama
        j = min(i0 + 8, len(m15) - 1)
        sesudah = m15[j]["c"]
        low_sesudah = min(c["l"] for c in m15[i0:j + 1])
        high_sesudah = max(c["h"] for c in m15[i0:j + 1])
        arah = ("TURUN (zona menahan, harga lanjut melemah)"
                if sesudah < c0["c"] else "NAIK (zona ditembus)")
        print(f"    - {c0['t'].strftime('%Y-%m-%d %H:%M')} UTC: harga masuk zona "
              f"di ${c0['c']:,.0f}; 2 jam kemudian ${sesudah:,.0f} "
              f"(low ${low_sesudah:,.0f} / high ${high_sesudah:,.0f}) -> {arah}")
        momen.append((nama, c0["t"].strftime("%Y-%m-%d %H:%M"),
                      round(c0["c"]), round(sesudah), arah))

# Simpan ringkasan momen untuk r1_hasil.txt
with open("r1_momen.txt", "w", encoding="utf-8") as f:
    for m in momen:
        f.write(f"{m[0]} | {m[1]} UTC | masuk ${m[2]:,} -> 2 jam kemudian "
                f"${m[3]:,} | {m[4]}\n")
print("\nRingkasan momen disimpan: r1_momen.txt")
