import json, random
kategori = ["tagihan", "teknis", "akun", "pengiriman"]
data = [{"teks": f"tiket {k} nomor {i}", "label": k} for k in kategori for i in range(5)]
assert len(data) == 20
random.seed(42); random.shuffle(data)
latih, evaluasi = data[:16], data[16:]
with open("dataset.jsonl", "w") as f:
    for d in latih: f.write(json.dumps(d) + "\n")
# baseline evaluasi: prediksi label terbanyak di latih
from collections import Counter
mayoritas = Counter(d["label"] for d in latih).most_common(1)[0][0]
akurasi = sum(d["label"] == mayoritas for d in evaluasi) / len(evaluasi)
print(f"621 PASS 20 contoh -> 16 latih/4 evaluasi, baseline mayoritas akurasi {akurasi:.0%}; LoRA melatih adapter kecil, bukan semua bobot")
