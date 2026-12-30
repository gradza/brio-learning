
# Computer vision dasar: gambar = angka. Grayscale, threshold, tepi (Sobel).
def ke_grayscale(rgb):  # bobot luminansi standar
    return [[round(0.299*r+0.587*g+0.114*b) for r,g,b in baris] for baris in rgb]
def threshold(gray,t=128):
    return [[255 if v>=t else 0 for v in baris] for baris in gray]
def tepi_sobel(gray):
    h,w=len(gray),len(gray[0]); out=[[0]*w for _ in range(h)]
    for y in range(1,h-1):
        for x in range(1,w-1):
            gx=(-gray[y-1][x-1]-2*gray[y][x-1]-gray[y+1][x-1]
                +gray[y-1][x+1]+2*gray[y][x+1]+gray[y+1][x+1])
            gy=(-gray[y-1][x-1]-2*gray[y-1][x]-gray[y-1][x+1]
                +gray[y+1][x-1]+2*gray[y+1][x]+gray[y+1][x+1])
            out[y][x]=min(255,abs(gx)+abs(gy))
    return out
def buat_gambar(jenis,n=16):
    if jenis=="kotak":   return [[(255,255,255) if 4<=x<12 and 4<=y<12 else (0,0,0) for x in range(n)] for y in range(n)]
    if jenis=="gradasi": return [[(x*16,x*16,x*16) for x in range(n)] for y in range(n)]
    # papan catur blok 4px hitam/putih (catur 1px: gradien Sobel saling meniadakan!)
    return [[(255,255,255) if (x//4+y//4)%2 else (0,0,0) for x in range(n)] for y in range(n)]

if __name__=="__main__":
    assert ke_grayscale([[(0,0,0),(255,255,255)]])==[[0,255]]      # hitam & putih
    assert ke_grayscale([[(255,0,0)]])[0][0]==76                   # merah murni ~76
    hasil={}
    for jenis in ("kotak","gradasi","catur"):
        gray=ke_grayscale(buat_gambar(jenis)); biner=threshold(gray); tepi=tepi_sobel(gray)
        kuat=sum(1 for baris in tepi for v in baris if v>200)
        hasil[jenis]=kuat
        print(jenis,"piksel tepi kuat:",kuat,"putih biner:",sum(v==255 for b in biner for v in b))
    assert hasil["catur"]>hasil["kotak"]>hasil["gradasi"]           # kontras tajam = tepi jelas
    assert 640*480==307200                                          # piksel gambar 640x480
    print("OK 589: grayscale/threshold/Sobel pada 3 gambar; catur tepinya terkuat")
