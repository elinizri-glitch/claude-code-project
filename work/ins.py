import ezdxf,sys,collections
from ezdxf import recover
f=sys.argv[1]
try: d=ezdxf.readfile(f)
except Exception as e:
    print('recover',e); d,a=recover.readfile(f)
print(f[-6:],'units',d.header.get('$INSUNITS'),[l.name for l in d.layouts])
m=d.modelspace(); c=collections.Counter((e.dxf.layer,e.dxftype()) for e in m)
print('MSP',c.most_common(70))
for l in d.layouts:
    if l.name!='Model': print(l.name,len(l),collections.Counter(e.dxftype() for e in l), [(v.dxf.center,v.dxf.width,v.dxf.height,v.dxf.view_center_point,v.dxf.view_height) for v in l.query('VIEWPORT')])
b=collections.Counter(i.dxf.name for i in m.query('INSERT')); print('INS',len(b),b.most_common(150))
