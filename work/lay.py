import pymupdf,sys,collections
S=sys.argv[1]
for n in sys.argv[2:]:
    d=pymupdf.open(f'{S}/{n}.pdf');p=d[0]
    c=collections.Counter(); f=collections.Counter()
    for g in p.get_drawings():
        c[g.get('layer')]+=1
        if g.get('fill') is not None: f[(g.get('layer'),tuple(round(x,2) for x in g['fill']))]+=1
    print('==',n,p.rotation,[ (k,v) for k,v in c.most_common(60)])
    print('  fills',f.most_common(25))
