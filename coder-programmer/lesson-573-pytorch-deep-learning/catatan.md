# 573 Deep Learning PyTorch
## Konsep
Model = fungsi berparameter; tensor array multidimensi yang mengingat operasi untuk gradien otomatis. Loop selalu: forward (prediksi) -> loss (MSE) -> loss.backward() (gradien) -> optimizer.step() (perbarui parameter) -> zero_grad. Epoch = satu putaran data; lr terlalu besar melompat, terlalu kecil lambat.
## Latihan & uji
`main.py`: pola y=3x-2, prediksi x=5 mendekati 13; lr 0.001 (lambat, prediksi 11,20), 0.05 (stabil, 12,98), 0.2 (DIVERGEN/meledak pada setup ini — lr terlalu besar tidak stabil) — angka tercetak saat run.
## Refleksi
Urutan loop tak berubah dari model mainan sampai besar; yang berubah skala.
## Kuis
"Peran optimizer.step()?" Jawaban: **memperbarui parameter berdasarkan gradien** (indeks 1).
## Catatan jujur
torch TIDAK terpasang; ini simulasi gradient descent murni Python (gradien diturunkan manual), BUKAN PyTorch/autograd. Konsep loop-nya sama, API-nya tidak dijalankan.
