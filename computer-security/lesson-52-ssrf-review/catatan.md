# id52 SSRF — ronde 2+3
- Fix berlapis: allowlist host, skema http/https, tolak userinfo, blokir IP privat/loopback/link-local (169.254.169.254 metadata).
- Ronde3: semua hasil DNS dicek + pin IP (anti rebinding); redirect divalidasi ulang tiap hop.
- Kuis inti: validasi URL saja tak cukup bila DNS/redirect bisa berbelok ke internal.
