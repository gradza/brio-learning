import statistics
data=[100,110,120,130,140,150,160,170,180,190,200,210,220,230,240,250,260,270,5000,9000]
s=sorted(data); mean=statistics.mean(data); med=statistics.median(data)
p95=s[int(0.95*len(s))-1]
print(f"mean={mean:.1f} median={med} max={max(data)} p95~{p95}")
assert med==195 and mean>700  # outlier menarik mean, median tahan
print("OK 456 laporkan median+p95, bukan mean saja")
