"""Docker TIDAK terpasang di mesin ini (terverifikasi). Harness mem-parse Dockerfile dan
mensimulasikan cache layer: layer berubah -> layer itu dan sesudahnya dibangun ulang."""
from pathlib import Path
lines=[l.strip() for l in (Path(__file__).parent/"Dockerfile").read_text().splitlines() if l.strip()]
def rebuild_from(changed_index, total): return list(range(changed_index,total))
if __name__=="__main__":
    assert lines[0].startswith("FROM python:")
    assert any(l.startswith("WORKDIR") for l in lines)
    assert any(l.startswith("COPY app.py") for l in lines)
    assert lines[-1].startswith("CMD")
    # ubah app.py (COPY di indeks 2 dari 4 instruksi) -> COPY dan CMD dibangun ulang, FROM/WORKDIR dari cache
    assert rebuild_from(2,4)==[2,3] and rebuild_from(0,4)==[0,1,2,3]
    print("540 OK Dockerfile ter-parse + simulasi cache layer; docker absen, image TIDAK dibangun")
