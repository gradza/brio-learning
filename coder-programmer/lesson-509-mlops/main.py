"""509: model berversi + log CSV input/output, drift, rollback."""
import csv, pathlib, statistics
HERE = pathlib.Path(__file__).parent
MODELS = {"v1": lambda x: 2*x + 1, "v2": lambda x: 2.1*x + 0.5}
aktif = ["v2"]
def prediksi(x, versi=None):
    v = versi or aktif[0]
    y = MODELS[v](x)
    with open(HERE/"prediksi-log.csv","a",newline="") as f:
        csv.writer(f).writerow([v, x, round(y,3)])
    return y
(HERE/"prediksi-log.csv").write_text("versi,input,output\n")
latih = [10,12,11,13,12,11,10,12]           # distribusi saat pelatihan
produksi = [10,11,12,30,34,31,33,35]        # bergeser: drift
for x in produksi: prediksi(x)
geser = abs(statistics.mean(produksi) - statistics.mean(latih)) / statistics.pstdev(latih)
print(f"rata-rata latih={statistics.mean(latih):.2f} produksi={statistics.mean(produksi):.2f} geser={geser:.1f} sigma")
assert geser > 2                              # ambang drift terlampaui
# Skenario rollback: drift + error naik -> kembali ke v1 sambil investigasi
aktif[0] = "v1"
assert prediksi(10) == 21
print("rollback ke v1; log CSV mencatat versi tiap prediksi")
(HERE/"monitoring.md").write_text(
 "# 509 monitoring\n\nMetrik: rata-rata/std input (drift), error prediksi, "
 "latensi, % output di luar rentang, versi model aktif.\n"
 "Rollback bila drift >2 sigma DAN error naik >20% selama 1 jam, atau "
 "output anomali >5%: aktifkan versi sebelumnya, bekukan rilis model baru.\n")
print("509 OK")
