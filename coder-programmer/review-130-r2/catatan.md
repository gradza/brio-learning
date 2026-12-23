# Review 130 ronde 2 — Memoization
Sub-masalah tangga dihitung ulang eksponensial oleh cara naif; cache dict membuat tiap n dihitung sekali (harga: memori O(n)). Memo tidak membantu bila argumen selalu baru / hasil tak pernah dipakai ulang.
Kuis: argumen selalu baru -> hampir tak ada keuntungan kecepatan, memori bertambah karena hasil tersimpan tak terpakai ulang.
