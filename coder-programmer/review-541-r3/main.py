# Gradient descent untuk regresi, bandingkan hasil tertutup
xs=[1.,2,3,4,5]; ys=[2.9,5.1,6.8,9.2,10.9]
w=b=0.0; lr=0.01
for _ in range(3000):
    gw=sum(2*(w*x+b-y)*x for x,y in zip(xs,ys))/len(xs)
    gb=sum(2*(w*x+b-y) for x,y in zip(xs,ys))/len(xs)
    w-=lr*gw; b-=lr*gb
assert abs(w-2)<0.05 and abs(b-1)<0.15, (w,b)
print(f"PASS review-541-r3 gradient descent w={w:.3f} b={b:.3f}")
