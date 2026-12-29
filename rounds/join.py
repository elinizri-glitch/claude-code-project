"the film back from its parts: python3 join.py film.mp4 init_bytes part0.mp4 part1.mp4 ..."
import sys
with open(sys.argv[1],'wb') as o:
    for i,p in enumerate(sys.argv[3:]):
        with open(p,'rb') as f:
            if i: f.seek(int(sys.argv[2]))
            while b:=f.read(1<<22): o.write(b)
