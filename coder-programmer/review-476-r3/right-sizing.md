# Right-sizing autoscaling

Puncak 2.88 satuan; instance 0,75 x6 mencukupi pada target 70%.
- Hari 1-2: 1 instance kecil sejajar (canary ~10% traffic), guardrail aktif
- Hari 3-4: separuh kapasitas kecil + autoscaling 2-6, jadwal Senin diuji
- Hari 5-7: penuh; Senin 09.00 puncak pertama jadi gerbang go/no-go
Guardrail: rollback otomatis bila p95 > 270ms 10 mnt, error > 0,1% 5 mnt, atau CPU > 85% 10 mnt.
Traffic 2,5x melampaui maks 6 instance: mitigasi naikkan batas maks + load shedding endpoint nonkritis. Satu AZ mati: kapasitas tersisa 3,0 vs butuh 2,88, lolos tipis tanpa headroom.
Keputusan GO bersyarat; hemat bersih ~Rp5.17jt/bulan. Tidak layak bila puncak Senin rutin melampaui model atau guardrail rollback terpicu 2x dalam 7 hari.
