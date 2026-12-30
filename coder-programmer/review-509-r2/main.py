"""Simulasi insiden model & rollback otomatis (stdlib).

v1 stabil (ambang 0,50), v2 agresif (ambang 0,35). 6 batch: 2 normal,
1 anomali sesaat, 3 degradasi persisten. Rollback v2->v1 hanya bila error rate > 0,40 selama 2 batch berturut-turut. Log JSON ditulis ke rollback_log.json.
"""
import json
from pathlib import Path

THRESHOLD = {"v1": 0.50, "v2": 0.35}
ERROR_LIMIT = 0.40
CONSECUTIVE = 2


def make_batch(kind, n=100):
    """(skor, label) deterministik per jenis batch."""
    rows = []
    for i in range(n):
        if kind == "normal":       # skor selaras label, error rendah
            label = 1 if i % 2 == 0 else 0
            score = 0.8 if label else 0.2
            if i % 20 == 0:
                score = 0.2 if label else 0.8  # 5% noise
        elif kind == "anomali":    # lonjakan sesaat: 30% salah, di bawah batas rollback
            label = 1 if i % 2 == 0 else 0
            correct = 0.8 if label else 0.2
            score = (0.2 if label else 0.8) if i < 30 else correct
        else:                      # degradasi: hubungan skor-label terbalik
            label = 1 if i % 2 == 0 else 0
            score = 0.15 if label else 0.85
            if i % 4 == 0:
                score = 0.8 if label else 0.2
        rows.append((score, label))
    return rows


def metrics(rows, version):
    thr = THRESHOLD[version]
    preds = [1 if s >= thr else 0 for s, _ in rows]
    return {
        "positive_rate": round(sum(preds) / len(rows), 3),
        "mean_score": round(sum(s for s, _ in rows) / len(rows), 3),
        "error_rate": round(sum(p != y for p, (_, y) in zip(preds, rows)) / len(rows), 3),
    }


def main() -> None:
    kinds = ["normal", "normal", "anomali", "degradasi", "degradasi", "degradasi"]
    active, streak, log = "v2", 0, []
    for idx, kind in enumerate(kinds, 1):
        m = metrics(make_batch(kind), active)
        before = active
        streak = streak + 1 if m["error_rate"] > ERROR_LIMIT else 0
        if active == "v2" and streak >= CONSECUTIVE:
            active = "v1"
            reason = f"error {m['error_rate']} > {ERROR_LIMIT} selama {streak} batch berturut-turut"
        elif active == "v1" and m["error_rate"] > ERROR_LIMIT:
            reason = "sudah di v1; degradasi data berlanjut, v2 tetap dilarang"
        elif m["error_rate"] > ERROR_LIMIT:
            reason = "lonjakan pertama: pantau, belum rollback (anti reaksi sesaat)"
        else:
            reason = "metrik dalam batas"
        log.append({"batch": idx, "kind": kind, "timestamp": f"2026-12-26T22:{idx:02d}:00+07:00",
                    "version_before": before, "version_after": active,
                    "metrics": m, "reason": reason})
        print(f"batch {idx} {kind:10s} aktif={before} pos={m['positive_rate']} "
              f"mean={m['mean_score']} err={m['error_rate']} -> {active} ({reason})")

    # Anomali sesaat (batch 3) tidak memicu rollback; degradasi persisten ya.
    assert log[2]["version_after"] == "v2", log[2]
    assert log[3]["version_after"] == "v2", "batch degradasi pertama belum rollback"
    assert log[4]["version_after"] == "v1", "batch degradasi kedua harus rollback"
    assert log[0]["metrics"]["error_rate"] <= ERROR_LIMIT
    out = Path(__file__).with_name("rollback_log.json")
    out.write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(f"log JSON: {out.name} ({len(log)} entri)")
    print("OK 509-r2: anomali sesaat aman, degradasi persisten rollback — assert lulus")


if __name__ == "__main__":
    main()
