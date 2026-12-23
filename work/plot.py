import json,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
i=sys.argv[1]; o=json.load(open(f'f{i}.json'))
fig=plt.figure(figsize=(26,15)); ax=fig.add_axes([.02,.02,.97,.97])
C={'A-WLB':'r','A-WLC':'k','C-GEVES':'m','A-LN1':'b','A-LN2':'#0a0','A-LN3':'c','A-LN4':'orange','A-AREA':'#ccc','A-HL':'y'}
for l,c in C.items():
    if l in o['lines']: ax.add_collection(LineCollection([((s[0],s[1]),(s[2],s[3])) for s in o['lines'][l]],colors=c,linewidths=1.1,label=l))
P={'FP_6':'r','FP_41':'k','FP_109':'b','FP_43':'m','FP_92':'g','SOLID':'#888'}
for h in o['hatch']:
    if h['layer'] in('A-WLBH',):
        for p in h['p']:
            if p: ax.fill([q[0] for q in p],[q[1] for q in p],color=P.get(h['pat'],'orange'),alpha=.3)
for n in o['ins']:
    if n['layer'] in('A-WIN','A-DOR','A-SAN') and n['bb']:
        b=n['bb']; ax.plot([b[0],b[2],b[2],b[0],b[0]],[b[1],b[1],b[3],b[3],b[1]],color='#08c',lw=.6)
ax.set_xlim(1700,5900);ax.set_ylim(-1950,150);ax.set_aspect('equal');ax.grid(alpha=.3);ax.legend()
ax.set_xticks(range(1700,5900,100));ax.set_yticks(range(-1900,200,100));ax.tick_params(labelsize=7)
fig.savefig(f'plot{i}.png',dpi=75)
print(i,sorted({h['pat'] for h in o['hatch'] if h['layer']=='A-WLBH'}))
