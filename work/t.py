import pymupdf,sys
for n in ('N1','N2','N3','CARP','ALU','P7','P6'):
    d=pymupdf.open(f'../src/{n}.pdf'); print('==',n,len(d),[ (round(p.rect.width),round(p.rect.height)) for p in d][:3])
    if n in('P7','P6'):
        for b in d[0].get_text('blocks'):
            s=b[4].replace('\n',' ').strip()
            if len(s)>25: print('  ',s[:200])
    for im in d[0].get_images(): print('  img',im[2:4])
