import random
random.seed(42)
# Pola nyata y=2x+noise; model hafalan (lookup) vs model umum (regresi linear sederhana)
data=[(x,2*x+random.uniform(-1,1)) for x in range(40)]
latih,uji=data[:30],data[30:]
hafalan=dict(latih)
def prediksi_hafalan(x): return hafalan.get(x,0.0)  # x baru -> tebakan buruk
n=len(latih); mx=sum(x for x,_ in latih)/n; my=sum(y for _,y in latih)/n
slope=sum((x-mx)*(y-my) for x,y in latih)/sum((x-mx)**2 for x,_ in latih)
def prediksi_umum(x): return my+slope*(x-mx)
def mse(pred,ds): return sum((pred(x)-y)**2 for x,y in ds)/len(ds)
print(f"429 latih: hafalan MSE={mse(prediksi_hafalan,latih):.3f} umum MSE={mse(prediksi_umum,latih):.3f}")
print(f"429 uji  : hafalan MSE={mse(prediksi_hafalan,uji):.3f} umum MSE={mse(prediksi_umum,uji):.3f}")
assert mse(prediksi_hafalan,latih)==0.0
assert mse(prediksi_umum,uji) < mse(prediksi_hafalan,uji)
print("429 OK overfitting terbukti: sempurna di latih, runtuh di uji; model umum menang di data baru")
