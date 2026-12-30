import math
x = [0, .2, .4, .6, .8, 1.0]; y = [0, 0, 0, 1, 1, 1]
def sigmoid(z): return 1/(1+math.exp(-z))
def loss(w, b):
    return -sum(yi*math.log(sigmoid(w*xi+b)) + (1-yi)*math.log(1-sigmoid(w*xi+b))
                for xi, yi in zip(x, y))/len(x)
def grad(w, b):
    p = [sigmoid(w*xi+b) for xi in x]
    return sum((pi-yi)*xi for pi, yi, xi in zip(p, y, x))/len(x), sum(pi-yi for pi, yi in zip(p, y))/len(x)
dw, db = grad(0, 0); eps = 1e-5
dw_num = (loss(eps, 0)-loss(-eps, 0))/(2*eps); db_num = (loss(0, eps)-loss(0, -eps))/(2*eps)
print(f"grad analitis dw={dw:.6f} db={db:.6f}; numerik dw={dw_num:.6f} db={db_num:.6f}")
assert abs(dw-dw_num) < 1e-4 and abs(db-db_num) < 1e-4
hasil = {}
for lr in (0.05, 0.5, 5.0):
    w = b = 0.0; awal = loss(w, b)
    for _ in range(300):
        dw, db = grad(w, b); w -= lr*dw; b -= lr*db
    acc = sum((sigmoid(w*xi+b) >= .5) == bool(yi) for xi, yi in zip(x, y))/len(x)
    hasil[lr] = (w, b, awal, loss(w, b), acc)
    print(f"lr={lr}: loss {awal:.4f}->{loss(w,b):.4f} w={w:.3f} b={b:.3f} acc={acc:.2f}")
w, b = hasil[0.5][0], hasil[0.5][1]
print(f"prediksi x=.45 p={sigmoid(w*.45+b):.3f}, x=.55 p={sigmoid(w*.55+b):.3f}")
assert hasil[0.5][3] < hasil[0.05][3] and hasil[0.5][4] == 1.0
print("558-r2 PASS")
