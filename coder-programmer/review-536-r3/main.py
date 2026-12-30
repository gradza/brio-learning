import json,os
from datetime import datetime,timezone
import requests
URL="https://api.open-meteo.com/v1/forecast?latitude=-6.2&longitude=106.8&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
def ambil(url):
    os.makedirs("data",exist_ok=True)
    try:
        r=requests.get(url,timeout=5); r.raise_for_status(); data=r.json(); sumber="api"
        with open("data/raw.json","w",encoding="utf-8") as f: json.dump(data,f,indent=2,ensure_ascii=False)
    except (requests.Timeout,requests.ConnectionError,requests.HTTPError) as e:
        print(f"PERINGATAN: API gagal ({type(e).__name__}), memakai cache data/raw.json")
        with open("data/raw.json",encoding="utf-8") as f: data=json.load(f)
        sumber="cache"
    cur=data.get("current") or {}
    suhu=cur.get("temperature_2m"); lembap=cur.get("relative_humidity_2m"); angin=cur.get("wind_speed_10m")
    for nama,v in [("temperature_2m",suhu),("relative_humidity_2m",lembap),("wind_speed_10m",angin)]:
        if v is None:
            with open("data/errors.log","a") as f: f.write(f"kunci hilang: {nama}\n")
    kategori=None if suhu is None else "sejuk" if suhu<26 else "hangat" if suhu<=32 else "panas"
    ringkas={"kota":"Jakarta","diambil":datetime.now(timezone.utc).isoformat(),
             "suhu":suhu,"kelembapan":lembap,"angin":angin,"kategori":kategori,"sumber":sumber}
    with open("data/summary.json","w",encoding="utf-8") as f: json.dump(ringkas,f,indent=2,ensure_ascii=False)
    return ringkas
r1=ambil(URL); assert r1["sumber"]=="api" and r1["suhu"] is not None
r2=ambil("https://tidak-valid.example.invalid/cuaca"); assert r2["sumber"]=="cache" and r2["suhu"]==r1["suhu"]
print("536 r3 PASS online->cache:",r1)
