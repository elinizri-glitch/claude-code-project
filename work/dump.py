import ezdxf,sys,json,math
from ezdxf import path,bbox
from ezdxf.disassemble import recursive_decompose
i=sys.argv[1]; d=ezdxf.readfile(f'../dxf/F{i}.dxf'); m=d.modelspace()
out={'lines':{},'hatch':[],'ins':[],'grid':[],'text':[]}
def segs(ents):
    r=[]
    for e in ents:
        t=e.dxftype()
        if t=='LINE': r.append([e.dxf.start.x,e.dxf.start.y,e.dxf.end.x,e.dxf.end.y])
        elif t in('ARC','CIRCLE','LWPOLYLINE','ELLIPSE','SPLINE','POLYLINE'):
            try: v=list(path.make_path(e).flattening(1.0))
            except Exception: continue
            r+= [[a.x,a.y,b.x,b.y] for a,b in zip(v,v[1:])]
    return r
for e in m:
    L=e.dxf.layer;t=e.dxftype()
    if t in('LINE','ARC','CIRCLE','LWPOLYLINE'): out['lines'].setdefault(L,[]).extend(segs([e]))
    elif t=='HATCH':
        ps=[]
        for p in e.paths.rendering_paths(e.dxf.hatch_style):
            try: ps.append([[q.x,q.y] for q in path.from_hatch_boundary_path(p).flattening(1)])
            except Exception as x: pass
        out['hatch'].append(dict(layer=L,pat=e.dxf.pattern_name,solid=e.dxf.solid_fill,color=e.dxf.color,rgb=e.rgb,p=ps))
    elif t=='MTEXT': out['text'].append([L,e.plain_text().strip(),e.dxf.insert.x,e.dxf.insert.y])
    elif t=='INSERT':
        try: s=segs(recursive_decompose([e]))
        except Exception as x: s=[]
        xs=[a for g in s for a in(g[0],g[2])];ys=[a for g in s for a in(g[1],g[3])]
        out['ins'].append(dict(layer=L,name=e.dxf.name,x=e.dxf.insert.x,y=e.dxf.insert.y,rot=e.dxf.rotation,sx=e.dxf.xscale,sy=e.dxf.yscale,bb=[min(xs),min(ys),max(xs),max(ys)] if xs else None,at=[a.dxf.text for a in e.attribs],n=len(s),segs=s if len(s)<400 else []))
json.dump(out,open(f'f{i}.json','w'),ensure_ascii=False)
