"""Regresi linear y=w*x+b: solusi tertutup (least squares) + gradient descent, stdlib saja."""
def closed_form(xs,ys):
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    w=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    return w, my-w*mx
def gradient_descent(xs,ys,lr=0.01,epochs=2000):
    w=b=0.0; n=len(xs)
    for _ in range(epochs):
        gw=sum(2*(w*x+b-y)*x for x,y in zip(xs,ys))/n
        gb=sum(2*(w*x+b-y) for x,y in zip(xs,ys))/n
        w-=lr*gw; b-=lr*gb
    return w,b
def mse(xs,ys,w,b): return sum((w*x+b-y)**2 for x,y in zip(xs,ys))/len(xs)
if __name__=="__main__":
    xs=[1,2,3,4,5]; ys=[3,5,7,9,11]  # y=2x+1 persis
    w,b=closed_form(xs,ys); assert abs(w-2)<1e-9 and abs(b-1)<1e-9 and mse(xs,ys,w,b)<1e-18
    w2,b2=gradient_descent(xs,ys); assert abs(w2-2)<0.01 and abs(b2-1)<0.05, (w2,b2)
    xs2=[1,2,3,4]; ys2=[2.1,3.9,6.2,7.8]  # bernoise, sekitar y=2x
    w3,b3=closed_form(xs2,ys2); assert 1.8<w3<2.1 and mse(xs2,ys2,w3,b3)<mse(xs2,ys2,0,0)
    print(f"541 OK tertutup w={w:.3f} b={b:.3f}; GD w={w2:.3f} b={b2:.3f}; noise w={w3:.3f}")
