# Simulasi training loop tanpa torch: tensor=[list], nn.Linear=w*x+b, MSE, gradien manual, SGD step.
def latih(lr, epochs=300):
    xs=[1.0,2.0,3.0,4.0]; ys=[3*x-2 for x in xs]  # pola latihan y=3x-2
    w,b=0.0,0.0
    for epoch in range(epochs):
        grad_w=grad_b=loss=0.0
        for x,y in zip(xs,ys):                     # forward + loss
            err=(w*x+b)-y; loss+=err*err
            grad_w+=2*err*x; grad_b+=2*err         # backward (turunan MSE)
        n=len(xs); grad_w/=n; grad_b/=n
        w-=lr*grad_w; b-=lr*grad_b                 # optimizer.step()
        # zero_grad: gradien dihitung ulang dari nol tiap epoch di atas
    return w,b,loss/len(xs)
for lr in [0.001,0.05,0.2]:
    w,b,loss=latih(lr)
    if abs(w)>1e6: print(f"lr={lr}: DIVERGEN (w meledak, loss tak hingga) - lr terlalu besar tidak stabil")
    else: print(f"lr={lr}: w={w:.3f} b={b:.3f} loss={loss:.4f} prediksi x=5 -> {w*5+b:.2f} (target 13)")
w,b,loss=latih(0.05)
assert abs(w-3)<0.05 and abs(b+2)<0.15 and abs((w*5+b)-13)<0.3
w_kecil,_,_=latih(0.001); assert abs(w_kecil-3)>abs(w-3)  # lr kecil belajar lebih lambat
print("573 PASS gradient descent manual mendekati y=3x-2")
