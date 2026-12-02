# L74 Kuis Ronde 2 (baru)
Q1: Apa beda local notification dan push notification?
A1: Local dibuat & dijadwalkan di perangkat sendiri; push dikirim dari server lewat APNs/FCM.
Q2: Kapan memakai push, bukan local?
A2: Bila pemicu datang dari server/pihak lain (contoh: pesan chat masuk, promo dari server).
Q3: Mengapa pengingat yang dibatalkan tidak boleh terkirim?
A3: Karena pengguna sudah membatalkannya — mengirimnya merusak kepercayaan & bisa dianggap spam.
