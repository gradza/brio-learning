# Review 134 ronde 3 — Kapasitas & autoscaling
Merata 40 rps: C 133% overload. Weighted 2:2:1: semua 80%. Puncak 75 @80% perlu 93,75 kapasitas; punya 50 -> +3 instance 20 rps = 110. Scale out/in dengan ambang+durasi+cooldown+min/maks, pre-scale terjadwal. Scale out lebih murah & redundan daripada upgrade C.
Kuis: instance belum siap menerima traffic -> readiness health check.
