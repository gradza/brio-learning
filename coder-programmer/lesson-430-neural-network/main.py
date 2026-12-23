import math,random
random.seed(7)
# MLP 2-4-1 belajar XOR dengan backprop murni Python
def sig(z): return 1/(1+math.exp(-z))
W1=[[random.uniform(-1,1) for _ in range(2)] for _ in range(4)]; b1=[0.0]*4
W2=[random.uniform(-1,1) for _ in range(4)]; b2=0.0
data=[([0,0],0),([0,1],1),([1,0],1),([1,1],0)]
lr=0.5
for epoch in range(4000):
    for x,y in data:
        h=[sig(W1[j][0]*x[0]+W1[j][1]*x[1]+b1[j]) for j in range(4)]
        out=sig(sum(W2[j]*h[j] for j in range(4))+b2)
        d_out=(out-y)*out*(1-out)
        d_h=[d_out*W2[j]*h[j]*(1-h[j]) for j in range(4)]
        for j in range(4):
            W2[j]-=lr*d_out*h[j]; W1[j][0]-=lr*d_h[j]*x[0]; W1[j][1]-=lr*d_h[j]*x[1]; b1[j]-=lr*d_h[j]
        b2-=lr*d_out
def prediksi(x):
    h=[sig(W1[j][0]*x[0]+W1[j][1]*x[1]+b1[j]) for j in range(4)]
    return sig(sum(W2[j]*h[j] for j in range(4))+b2)
hasil=[round(prediksi(x)) for x,_ in data]
assert hasil==[0,1,1,0], hasil
print("430 OK MLP 2-4-1 belajar XOR (backprop):",[round(prediksi(x),3) for x,_ in data])
