import cv2,glob,numpy as np
f=sorted(glob.glob('tex/*')); r=[]
for p in f:
    i=cv2.imread(p); i=cv2.resize(i,(230,230),interpolation=cv2.INTER_AREA); cv2.putText(i,p.split('/')[-1],(4,20),0,.55,(0,0,255),2); r.append(i)
while len(r)%8: r.append(np.zeros((230,230,3),np.uint8))
cv2.imwrite('sheet.png',np.vstack([np.hstack(r[k:k+8]) for k in range(0,len(r),8)]))
