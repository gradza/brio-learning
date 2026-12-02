# L78 Kuis Ronde 1 (Space)
Q: Yang diprediksi LLM saat menghasilkan teks?
A: Token/kata berikutnya yang paling mungkin muncul.
Verifikasi: ronde1.py — simulator bigram menghitung P(kata berikut | kata saat ini) lalu
melakukan sampling; temperature rendah = argmax (paling mungkin). BENAR.
SUBSTITUSI: tanpa LLM lokal — simulator prediksi token n-gram + sampling temperature.
