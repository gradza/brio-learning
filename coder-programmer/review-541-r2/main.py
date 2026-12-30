# Regresi linear dari nol: kuadrat terkecil tertutup
xs=[1,2,3,4,5]; ys=[3,5,7,9,11]  # y=2x+1 persis
n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
intercept=my-slope*mx
assert abs(slope-2)<1e-9 and abs(intercept-1)<1e-9
print(f"PASS review-541-r2 slope={slope} intercept={intercept}")
