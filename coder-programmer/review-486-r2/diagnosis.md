# Diagnosis 486 r2

Pembayaran adalah bottleneck sekaligus sumber error: rata-rata 60.5 ms vs cek_stok 18.6 ms, dan 8 dari 40 request gagal (20%) semuanya di tahap pembayaran (log-span.jsonl). Bucket durasi: {'<100': 27, '100-500': 13, '>500': 0}. Alert: error rate POST /checkout > 10% selama 5 menit atau request >500 ms > 5%.
