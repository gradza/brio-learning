t=open("runbook.md").read()
assert t.index("Mitigasi") < t.index("postmortem")
print("PASS 635 runbook: mitigasi sebelum akar masalah")
