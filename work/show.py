import json,collections
for i in '123':
    o=json.load(open(f'f{i}.json'))
    print('== F',i,'hatch',collections.Counter((h['layer'],h['pat'],h['color'],str(h['rgb'])) for h in o['hatch']).most_common(14))
    print([ (t[1],round(t[2]),round(t[3])) for t in o['text'] if t[0]=='A-GRID'])
    if i=='1':
        for l in ('A-FURN','A-WIN','A-DOR','A-SAN','A-LN1','A-LN2','A-STR','L-PLNT','A-HL'):
            print('--',l)
            for n in [n for n in o['ins'] if n['layer']==l][:200]:
                b=n['bb']; print(n['name'].split('-תוכנית')[0][:60],round(n['x']),round(n['y']),round(n['rot']),b and [round(v) for v in b],n['at'][:2])
