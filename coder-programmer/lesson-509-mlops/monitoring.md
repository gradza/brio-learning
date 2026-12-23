# 509 monitoring

Metrik: rata-rata/std input (drift), error prediksi, latensi, % output di luar rentang, versi model aktif.
Rollback bila drift >2 sigma DAN error naik >20% selama 1 jam, atau output anomali >5%: aktifkan versi sebelumnya, bekukan rilis model baru.
