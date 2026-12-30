# Refactor tanpa ubah perilaku: guard clause menggantikan nesting dalam
def label_stok(stok):
    if stok<0: raise ValueError("stok negatif")
    if stok==0: return "habis"
    if stok<5: return "menipis"
    return "aman"
assert [label_stok(s) for s in (0,3,9)]==["habis","menipis","aman"]
print("PASS review-543-r3 guard clause")
