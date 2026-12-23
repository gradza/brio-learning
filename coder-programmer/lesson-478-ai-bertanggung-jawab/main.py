"""478 AI bertanggung jawab: metrik per kelompok, disparity terdeteksi walau total tinggi."""
from pathlib import Path
# (benar, total) per kelompok; total tampak bagus, kelompok C tertinggal
kelompok = {"A": (950, 1000), "B": (920, 1000), "C": (140, 200)}
akurasi = {k: b / t for k, (b, t) in kelompok.items()}
total_akurasi = sum(b for b, _ in kelompok.values()) / sum(t for _, t in kelompok.values())
disparity = max(akurasi.values()) - min(akurasi.values())
lemah = min(akurasi, key=akurasi.get)
print({k: f"{v:.1%}" for k, v in akurasi.items()}, f"total={total_akurasi:.1%} disparity={disparity:.1%}")
assert total_akurasi > 0.90, "total memang tinggi (jebakan metrik agregat)"
assert lemah == "C" and akurasi["C"] == 0.70
assert disparity > 0.10, "disparity >10 poin harus terdeteksi sebagai masalah"
rt = (Path(__file__).parent / "red-team.md").read_text()
assert "system prompt" in rt and "Mitigasi privasi" in rt and "redaksi PII" in rt
print("OK 478: kelompok lemah C (70%) terdeteksi meski total 91,4%; artefak red-team+privasi ada")
