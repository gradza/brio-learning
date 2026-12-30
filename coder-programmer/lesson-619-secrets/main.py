import re
contoh = "API_KEY=[SECRET-REDACTED]\npassword = 'rahasia'\nDEBUG=true"
pola = re.compile(r"(?i)(api[_-]?key|password|token|secret)\s*=\s*\S+")
temuan = pola.findall(contoh)
assert len(temuan) == 2, temuan
print("619 PASS audit pola menemukan", temuan, "(nilai tidak dicetak)")
