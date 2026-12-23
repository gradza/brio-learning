"""475 SRE SLI/SLO/runbook: hitung SLI + error budget dari data simulasi."""
from pathlib import Path
# Data simulasi: 100.000 request, 60 gagal (5xx), SLO 99,9%
total, gagal = 100_000, 60
sli = (total - gagal) / total
slo = 0.999
budget_total = round((1 - slo) * total)          # 100 request boleh gagal
budget_sisa = budget_total - gagal        # 40
assert abs(sli - 0.9994) < 1e-9
assert budget_total == 100 and budget_sisa == 40
assert sli >= slo, "SLI masih di atas SLO"
# Skenario buruk: 150 gagal -> budget habis, freeze rilis
assert (total - 150) / total < slo
rb = (Path(__file__).parent / "RUNBOOK.md").read_text()
for bagian in ("## Gejala", "## 3 cek pertama", "## Rollback", "## Format status"):
    assert bagian in rb, f"runbook harus punya {bagian}"
print(f"SLI={sli:.4%} SLO={slo:.1%} error budget sisa={budget_sisa:.0f}/{budget_total:.0f} request")
print("OK 475: perhitungan SLI/budget benar, runbook lengkap")
