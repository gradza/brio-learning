import math, random
def sigmoid(x): return 1/(1+math.exp(-x))
# 1) Pengaruh bobot/bias pada satu neuron
for W,b in [([0.5,-0.3],0.1),([2.0,-0.3],0.1),([0.5,-0.3],-2.0)]:
    x=[0.8,0.2]; print("W",W,"b",b,"->",round(sigmoid(sum(a*w for a,w in zip(x,W))+b),4))
assert sigmoid(0.8*2.0+0.2*-0.3+0.1) > sigmoid(0.8*0.5+0.2*-0.3+0.1)
# 2) MLP 2-4-1 dilatih backprop pada XOR (pola non-linear)
random.seed(7)
X=[[0,0],[0,1],[1,0],[1,1]]; Y=[0,1,1,0]
W1=[[random.uniform(-1,1) for _ in range(4)] for _ in range(2)]; b1=[0.0]*4
W2=[random.uniform(-1,1) for _ in range(4)]; b2=0.0; lr=0.5
def forward(x):
    h=[sigmoid(x[0]*W1[0][j]+x[1]*W1[1][j]+b1[j]) for j in range(4)]
    return h,sigmoid(sum(h[j]*W2[j] for j in range(4))+b2)
loss_awal=sum((forward(x)[1]-y)**2 for x,y in zip(X,Y))/4
for epoch in range(3000):
    for x,y in zip(X,Y):
        h,out=forward(x); d_out=(out-y)*out*(1-out)
        d_h=[d_out*W2[j]*h[j]*(1-h[j]) for j in range(4)]
        for j in range(4): W2[j]-=lr*d_out*h[j]
        b2-=lr*d_out
        for i in range(2):
            for j in range(4): W1[i][j]-=lr*d_h[j]*x[i]
        for j in range(4): b1[j]-=lr*d_h[j]
loss_akhir=sum((forward(x)[1]-y)**2 for x,y in zip(X,Y))/4
pred=[round(forward(x)[1]) for x in X]
print(f"loss {loss_awal:.4f} -> {loss_akhir:.4f}, prediksi XOR {pred}")
assert loss_akhir < loss_awal/5 and pred==Y
print("558 OK neuron + backprop XOR")
