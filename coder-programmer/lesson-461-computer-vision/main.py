# Gambar sintetis 2x2 RGB (tensor HxWx3), grayscale + mask terang
img=[[[1.0,0.0,0.0],[0.2,0.2,0.2]],[[0.9,0.9,0.9],[0.0,0.0,1.0]]]
assert (len(img),len(img[0]),len(img[0][0]))==(2,2,3)
gray=[[sum(px)/3 for px in row] for row in img]
mask=[[1 if v>0.5 else 0 for v in row] for row in gray]
print("gray",gray,"mask",mask)
assert mask==[[0,0],[1,0]]
print("OK 461 grayscale kehilangan info warna, mask kehilangan gradasi")
