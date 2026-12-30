# Data drift: bandingkan rerata fitur produksi vs pelatihan
def drift(rerata_latih, rerata_prod, ambang=0.2):
    return abs(rerata_prod-rerata_latih)/max(abs(rerata_latih),1e-9) > ambang
assert drift(100,105) is False
assert drift(100,140) is True
# Rollback: registry model versi, tunjuk versi sebelumnya
registry={"v1":"model-a","v2":"model-b"}; aktif="v2"
aktif="v1"  # rollback satu langkah
assert registry[aktif]=="model-a"
print("PASS 637 drift terdeteksi + rollback versi model")
