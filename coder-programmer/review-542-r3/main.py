# Klasifikasi: akurasi saja menipu pada kelas tak seimbang -> precision/recall
y_true=[0]*95+[1]*5; y_pred=[0]*100
tp=sum(1 for a,b in zip(y_true,y_pred) if a==1 and b==1)
fn=sum(1 for a,b in zip(y_true,y_pred) if a==1 and b==0)
acc=sum(1 for a,b in zip(y_true,y_pred) if a==b)/len(y_true)
recall=tp/(tp+fn) if tp+fn else 0
assert acc==0.95 and recall==0.0
print(f"PASS review-542-r3 akurasi {acc} tapi recall {recall}")
