import fitz,glob,sys
for f in sorted(glob.glob(sys.argv[1]+'/*.pdf')):
    d=fitz.open(f); p=d[0]; print(f[-12:],len(d),p.rect.width/72*2.54,p.rect.height/72*2.54,len(p.get_drawings()),p.get_text()[:150].replace('\n','|'))
import openpyxl
wb=openpyxl.load_workbook(sys.argv[1]+'/fin.xlsx')
for ws in wb:
    print('##',ws.title)
    for r in ws.iter_rows(values_only=True):
        if any(r): print([c for c in r if c is not None])
