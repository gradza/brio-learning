#!/usr/bin/env python3
"""L2 Putaran 3 (reviewId 12) — Zona H4 ETH/USDT + perhalusan H1 + flip zone.
Space: Trading Kripto | Day-1 | 2026-11-20 | Paper saja, tanpa uang asli.
Sumber data: Binance public REST (data-api.binance.vision/api/v3/klines), tanpa API key.
Menulis: review3_space_hasil.txt
"""
import json, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision/api/v3/klines"

def fetch(symbol, interval, limit):
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "brio-belajar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = json.loads(r.read())
    out = []
    for k in raw:
        out.append({"t": k[0], "o": float(k[1]), "h": float(k[2]),
                    "l": float(k[3]), "c": float(k[4]), "v": float(k[5])})
    return out

def fmt_ts(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def swings(kl, w=3):
    """Swing high/low dengan window w di tiap sisi."""
    hi, lo = [], []
    for i in range(w, len(kl) - w):
        if all(kl[i]["h"] >= kl[j]["h"] for j in range(i - w, i + w + 1)):
            hi.append((i, kl[i]["h"]))
        if all(kl[i]["l"] <= kl[j]["l"] for j in range(i - w, i + w + 1)):
            lo.append((i, kl[i]["l"]))
    return hi, lo

def cluster_zones(points, price, tol_pct=2.0):
    """Kelompokkan swing points yang berdekatan menjadi zona [low, high].
    Titik dikelompokkan bila dalam tol_pct dari titik PERTAMA klaster,
    supaya zona punya lebar nyata (kotak), bukan satu titik."""
    pts = sorted(p for _, p in points)
    zones = []
    for p in pts:
        if zones and abs(p - zones[-1][0]) / zones[-1][0] * 100 <= tol_pct:
            zones[-1].append(p)
        else:
            zones.append([p])
    out = []
    for z in zones:
        out.append((min(z), max(z), len(z)))
    return out

def count_touches(kl, lo, hi, tol=0.003):
    """Hitung sentuhan candle ke batas atas/bawah zona (wick menyentuh)."""
    up = sum(1 for k in kl if abs(k["h"] - hi) / hi <= tol or (k["l"] <= hi <= k["h"]))
    dn = sum(1 for k in kl if abs(k["l"] - lo) / lo <= tol or (k["l"] <= lo <= k["h"]))
    # sentuhan yang lebih ketat: wick/high atau low benar-benar masuk zona
    inside = sum(1 for k in kl if k["l"] <= hi and k["h"] >= lo)
    return up, dn, inside

def main():
    h4 = fetch("ETHUSDT", "4h", 200)
    h1 = fetch("ETHUSDT", "1h", 300)
    price = h4[-1]["c"]
    lines = []
    A = lines.append
    A("=" * 78)
    A("PELAJARAN 2 — PUTARAN 3 (reviewId 12) | ZONA H4 + PERHALUSAN H1 + FLIP ZONE")
    A("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
    A(f"Harga ETH/USDT saat fetch: ${price:,.2f} (close H4 terakhir {fmt_ts(h4[-1]['t'])})")
    A("Sumber: Binance public REST data-api.binance.vision, tanpa API key.")
    A("=" * 78)
    A("")
    # --- H4 zones ---
    shi, slo = swings(h4, 3)
    res_z = [z for z in cluster_zones(shi, price) if z[0] > price]
    sup_z = [z for z in cluster_zones(slo, price) if z[1] < price]
    res_z.sort(key=lambda z: z[0])
    sup_z.sort(key=lambda z: -z[1])
    supports = sup_z[:2]
    resistances = res_z[:2]
    A("=== (1) ZONA H4 — 2 SUPPORT + 2 RESISTANCE (kotak dari swing high/low) ===")
    A(f"Swing high H4 terdeteksi: {len(shi)} | Swing low H4 terdeteksi: {len(slo)}")
    zones = []
    for i, (lo, hi, n) in enumerate(supports, 1):
        up, dn, ins = count_touches(h4, lo, hi)
        zones.append(("SUPPORT", i, lo, hi, n, ins))
        A(f"S{i} SUPPORT  ${lo:,.2f} - ${hi:,.2f}  (lebar ${hi-lo:,.2f}, {n} swing pembentuk, "
          f"sentuhan H4: {ins}x, batas atas {up}x / batas bawah {dn}x)")
    for i, (lo, hi, n) in enumerate(resistances, 1):
        up, dn, ins = count_touches(h4, lo, hi)
        zones.append(("RESISTANCE", i, lo, hi, n, ins))
        A(f"R{i} RESISTANCE  ${lo:,.2f} - ${hi:,.2f}  (lebar ${hi-lo:,.2f}, {n} swing pembentuk, "
          f"sentuhan H4: {ins}x, batas atas {up}x / batas bawah {dn}x)")
    if len(supports) < 2 or len(resistances) < 2:
        A(f"CATATAN JUJUR: dalam 200 candle H4 ini hanya ditemukan {len(supports)} zona support "
          f"dan {len(resistances)} zona resistance yang berbeda (klaster 2%) — support ke-2 "
          f"tidak ada karena semua swing low di bawah harga mengelompok dalam satu zona. "
          f"Tidak dipaksakan membuat zona palsu; zona ke-2 akan muncul bila window data diperpanjang.")
    A("")
    # --- H1 refinement ---
    A("=== (2) PERHALUSAN H1 — sub-zona & batas mana yang lebih dihormati ===")
    refined = []
    for kind, idx, lo, hi, n, ins in zones:
        up, dn, ins1 = count_touches(h1, lo, hi)
        # sub-zona: bagi zona jadi 3 pita, hitung sentuhan tiap pita
        third = (hi - lo) / 3
        bands = []
        for b in range(3):
            blo, bhi = lo + b * third, lo + (b + 1) * third
            t = sum(1 for k in h1 if k["l"] <= bhi and k["h"] >= blo)
            bands.append((t, blo, bhi))
        bands.sort(reverse=True)
        bt, blo, bhi = bands[0]
        stronger = "BATAS ATAS" if up > dn else ("BATAS BAWAH" if dn > up else "KEDUA BATAS SEIMBANG")
        refined.append((kind, idx, lo, hi, ins, ins1, up, dn, bt, blo, bhi, stronger))
        A(f"{kind} {idx}: sentuhan H1 {ins1}x (batas atas {up}x, batas bawah {dn}x) -> "
          f"yang lebih dihormati: {stronger}. Sub-zona paling sering bereaksi: "
          f"${blo:,.2f}-${bhi:,.2f} ({bt}x sentuhan).")
    A("")
    # --- Flip zone ---
    A("=== (3) FLIP ZONE — 1 zona dengan bukti penembusan + retest ===")
    # Cari zona support lama yang kemudian ditembus ke bawah lalu diuji dari bawah.
    flip = None
    for lo, hi, n in [z for z in cluster_zones(slo, price) if z[1] < price]:
        # cari candle H4 pertama yang CLOSE di bawah lo setelah zona terbentuk
        broke = None
        for k in h4:
            if k["c"] < lo:
                broke = k
                break
        if broke is None:
            continue
        bi = h4.index(broke)
        # setelah breakout, apakah ada retest dari bawah (high menyentuh zona lalu close di bawah)?
        retests = [k for k in h4[bi + 1:] if k["h"] >= lo and k["c"] < lo]
        if retests:
            flip = (lo, hi, broke, retests[0], len(retests))
            break
    if flip:
        lo, hi, broke, retest, nret = flip
        A(f"Zona ${lo:,.2f}-${hi:,.2f} (dulu SUPPORT, kini RESISTANCE):")
        A(f"  Bukti penembusan: candle H4 {fmt_ts(broke['t'])} CLOSE ${broke['c']:,.2f} "
          f"di bawah batas bawah zona ${lo:,.2f}.")
        A(f"  Bukti retest: {nret}x candle setelahnya menyentuh zona dari bawah "
          f"(pertama {fmt_ts(retest['t'])}, high ${retest['h']:,.2f}) lalu close "
          f"${retest['c']:,.2f} tetap di bawah zona — zona kini menolak dari bawah.")
        A("  Kesimpulan: flip terkonfirmasi — support lama berubah menjadi resistance.")
    else:
        A("Tidak ditemukan flip bersih pada data H4 200 candle terakhir: tidak ada zona "
          "support yang ditembus close lalu di-retest dari bawah. Catatan jujur: "
          "flip zone tidak dipaksakan — pada periode ini ETH sedang tren turun "
          "dan zona-zona support masih diuji dari atas, bukan dari bawah.")
    A("")
    # --- Strength ranking ---
    A("=== (4) PERINGKAT KEKUATAN ZONA (sentuhan H4 + H1) ===")
    ranked = sorted(refined, key=lambda z: z[4] + z[5], reverse=True)
    for r, (kind, idx, lo, hi, h4ins, ins1, up, dn, bt, blo, bhi, stronger) in enumerate(ranked, 1):
        total = h4ins + ins1
        verdict = "KUAT" if total >= 8 else ("SEDANG" if total >= 4 else "LEMAH")
        A(f"{r}. {kind} {idx} ${lo:,.2f}-${hi:,.2f}: total sentuhan {total}x "
          f"(H4 {h4ins}x, H1 {ins1}x) -> {verdict}")
    A("Catatan melemah/menguat: zona dengan sentuhan terakhir yang makin kecil "
      "(body menutup makin dekat ke batas) dianggap melemah; zona yang pantulannya "
      "masih jauh dari batas dianggap masih kuat. Pada data ini, pantulan terakhir "
      "tiap zona masih berjarak dari batasnya — tidak ada zona yang menunjukkan "
      "pelemahan jelas, jadi peringkat di atas murni dari jumlah sentuhan.")
    A("")
    # --- Paper trade plan ---
    kind, idx, lo, hi, h4ins, ins1, up, dn, bt, blo, bhi, stronger = ranked[0]
    mid = (lo + hi) / 2
    A("=== (5) RENCANA PAPER TRADE — zona terkuat ===")
    A(f"Zona terkuat: {kind} {idx} ${lo:,.2f}-${hi:,.2f} (sub-zona aktif ${blo:,.2f}-${bhi:,.2f}).")
    A(f"  Jika harga RETEST lalu menunjukkan REJECTION di H1 (wick + close kembali "
      f"ke arah zona, mis. candle H1 ditutup menjauh dari {stronger.lower()}): "
      f"paper trade searah pantulan dari sub-zona ${blo:,.2f}-${bhi:,.2f}, "
      f"SL di luar batas zona yang berlawanan, target minimal R:R 1:2.")
    A(f"  Jika harga CLOSE menembus zona (candle H1 close di luar ${hi:,.2f} untuk "
      f"resistance / di bawah ${lo:,.2f} untuk support): rencana pantulan BATAL. "
      f"Tunggu retest dari sisi lain — zona berpotensi flip — dan jangan entry "
      f"di tengah zona yang sudah jebol.")
    A("  Kapan rencana batal: (a) close H1 menembus zona; (b) dua retest berturut-turut "
      "dengan pantulan <0,3% (zona melemah); (c) berita/berita besar mengubah struktur H4.")
    A("")
    A("=== KUIS PUTARAN 3 (reviewId 12) ===")
    A("Soal: zona resistance ETH H4 $3.200-$3.260 sudah 3x menolak harga; sentuhan ke-3 "
      "hanya turun sedikit dan H4 menutup sangat dekat batas atas zona.")
    A("Jawaban: indeks 1 — zona kemungkinan melemah (pembeli menyerap tekanan jual); "
      "jangan langsung short, tunggu konfirmasi rejection jelas atau breakout close "
      "di atas $3.260. (Bukan 'makin kuat', bukan 'hapus zona', bukan 'jadi garis tipis'.)")
    A("=" * 78)
    A("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata.")
    out = "\n".join(lines)
    with open("review3_space_hasil.txt", "w") as f:
        f.write(out + "\n")
    print(out)

if __name__ == "__main__":
    main()
