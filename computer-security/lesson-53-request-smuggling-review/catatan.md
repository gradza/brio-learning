# id53 HTTP Request Smuggling — ronde 2+3
- Akar: front-end & back-end beda tafsir batas request (CL.TE/TE.CL).
- Fix: fail closed — CL+TE bersamaan, CL ganda beda, obs-fold, spasi sebelum colon, TE obfuscated (\x0b) semua ditolak.
- Kuis inti: normalisasi longgar di satu lapis = celah desync.
