import sys
from PIL import Image
out,cols=sys.argv[1],int(sys.argv[2]); I=[Image.open(f) .convert('RGB') for f in sys.argv[3:]]; w,h=I[0].size; r=-(-len(I)//cols); M=Image.new('RGB',(w*cols,h*r))
for k,i in enumerate(I): M.paste(i,((k%cols)*w,(k//cols)*h))
M.save(out)
