import pymupdf,sys
from PIL import Image
n,cols,w,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
d=pymupdf.open(f'../src/{n}.pdf'); ims=[]
for i in range(a,min(b,len(d))):
    p=d[i]; pm=p.get_pixmap(matrix=pymupdf.Matrix(w/p.rect.width,w/p.rect.width)); ims.append(Image.frombytes('RGB',(pm.width,pm.height),pm.samples))
h=max(i.height for i in ims); r=-(-len(ims)//cols)
s=Image.new('RGB',(cols*w,r*h),'white')
for k,i in enumerate(ims): s.paste(i,((k%cols)*w,(k//cols)*h))
s.save(f'{n}_s{a}.png')
