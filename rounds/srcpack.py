"everything needed to go on with the next film in another chat, without film pictures: python3 srcpack.py pack out.json | open in.json folder"
import sys,os,json,base64,gzip,glob
B='/home/user/kokis360/'
if sys.argv[1]=='pack':
    F=[*glob.glob('*.py'),'pw.js','survey.json','piles.json','w/solved.json','w/points.npy','w/levels.json','s2/reg.json','st/Z.npy',*glob.glob('st/*.py'),'st/all.sh',*glob.glob('st/rounds/*.json'),*[f for f in glob.glob('st/tx/*') if not os.path.basename(f).startswith('q_') and not f.endswith('near.png')]]
    D={f:base64.b64encode(gzip.compress(open(f,'rb').read(),9)).decode() for f in F if os.path.exists(f)}
    how='Kokis status rounds. Folder goes to /home/user/kokis360. Next film: skill building-model-to-scale: frames, person, features; then towrld/reg.py lays the new film over survey.json (surveyor map, model metres: x east, y north, 0 = floor 0.00 = 17.65). Copy st/scene_2026_12_29.py to st/scene_<date>.py, change only what changed on site, compare with cmp.py, bake, all.sh, round.py. Never replace an older date: site/status/<date>/ of the page stays as it is. Repo with the page: rounds/README.md.'
    json.dump(dict(how=how,files=D),open(sys.argv[2],'w')); print(len(D),'files',os.path.getsize(sys.argv[2])//1024,'KB')
else:
    J=json.load(open(sys.argv[2])); print(J['how'])
    for f,b in J['files'].items(): p=os.path.join(sys.argv[3],f); os.makedirs(os.path.dirname(p) or '.',exist_ok=True); open(p,'wb').write(gzip.decompress(base64.b64decode(b)))
