# 43 XXE
Parser XML yang mengizinkan DTD/entitas eksternal bisa membaca file server & SSRF internal. Pencegahan terkuat: nonaktifkan DTD/entitas eksternal. Latihan: simulasi expand entitas internal/eksternal dari dict lab (bukan FS nyata) + parser aman menolak DOCTYPE/ENTITY termasuk Billion Laughs.
