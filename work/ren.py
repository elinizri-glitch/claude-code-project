import pymupdf,sys
S,n,w,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
d=pymupdf.open(f'{S}/{n}.pdf')
for i,p in enumerate(d):
    z=w/p.rect.width; p.get_pixmap(matrix=pymupdf.Matrix(z,z)).save(f'{out}/{n}_{i}.png')
