import os
y = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ci.yml")).read()
for wajib in ["lint:", "test:", "node-version: [18, 20]", "cache: npm",
              "cancel-in-progress: true", "if: always()", "GITHUB_STEP_SUMMARY"]:
    assert wajib in y, wajib
assert "needs:" not in y
print("556-r3 PASS struktural (push/Actions nyata tidak dibuktikan)")
