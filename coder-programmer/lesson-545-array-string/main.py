def ringkas_nilai(nilai):
    if not nilai:
        return {"tertinggi": None, "terendah": None, "rata_rata": None, "lulus": 0, "jumlah": 0}
    return {"tertinggi": max(nilai), "terendah": min(nilai),
            "rata_rata": sum(nilai)/len(nilai),
            "lulus": sum(1 for n in nilai if n >= 75), "jumlah": len(nilai)}
def balik_tiap_kata(kalimat):
    return " ".join(k[::-1] for k in kalimat.split(" "))
if __name__ == "__main__":
    r = ringkas_nilai([70,85,90,60])
    assert r == {"tertinggi":90,"terendah":60,"rata_rata":76.25,"lulus":2,"jumlah":4}, r
    assert ringkas_nilai([])["rata_rata"] is None  # array kosong tidak error
    assert ringkas_nilai([75])["lulus"] == 1  # batas 75 lulus
    assert balik_tiap_kata("belajar array itu seru") == "rajaleb yarra uti ures"
    asli=[70,85]; ringkas_nilai(asli); assert asli==[70,85]  # tidak mutasi
    print("545 OK", r)
