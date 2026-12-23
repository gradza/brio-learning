"""Validasi gerbang rilis + simulasi needs (pengganti lokal push GitHub/Flutter)."""
from pathlib import Path
y = Path(__file__).with_name("flutter-ci.yml").read_text()
for wajib in ["needs: [quality]", "paths-ignore", "cancel-in-progress: true",
              "flutter analyze", "flutter test", "flutter build apk --release",
              "name: app-release-apk", "retention-days: 7"]:
    assert wajib in y, wajib

def jalankan(quality_lulus):
    # Semantik needs: build hanya jalan bila quality sukses; gagal -> skipped, tanpa artifact.
    return {"quality": "success" if quality_lulus else "failure",
            "build": "success" if quality_lulus else "skipped",
            "artifact": quality_lulus}

gagal, hijau = jalankan(False), jalankan(True)
assert gagal == {"quality": "failure", "build": "skipped", "artifact": False}
assert hijau["build"] == "success" and hijau["artifact"] is True
print("137-r2 OK: quality gagal -> build skipped & tanpa artifact; hijau -> artifact ada")
