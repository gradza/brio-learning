# Neuron sigmoid AND dari nol, stdlib (numpy tidak dipakai agar pasti jalan).
import math
X = [[0,0],[0,1],[1,0],[1,1]]; y = [0,0,0,1]
def sigmoid(z): return 1/(1+math.exp(-z))
for lr in (0.01, 0.5, 5.0):
    w = [0.1, -0.1]; b = 0.0; catatan = {}
    for epoch in range(1001):
        p = [sigmoid(w[0]*x[0]+w[1]*x[1]+b) for x in X]
        loss = -sum(yi*math.log(pi)+(1-yi)*math.log(1-pi) for pi, yi in zip(p, y))/4
        if epoch in (0, 100, 500, 1000): catatan[epoch] = round(loss, 4)
        gw = [sum((p[i]-y[i])*X[i][j] for i in range(4))/4 for j in range(2)]
        gb = sum(p[i]-y[i] for i in range(4))/4
        w = [w[j]-lr*gw[j] for j in range(2)]; b -= lr*gb
    pred = [round(sigmoid(w[0]*x[0]+w[1]*x[1]+b), 3) for x in X]
    print(f"lr={lr}: loss {catatan} pred {pred}")
    if lr == 0.5:
        assert catatan[1000] < catatan[0] and pred[3] > 0.5 and max(pred[:3]) < 0.5
print("558-r3 PASS lr 0.01 lambat, 0.5 stabil, 5.0 langkah besar")
