import cv2,numpy as np,sys
c=int(sys.argv[2]); a=[cv2.imread(f) for f in sys.argv[3:]]; h=min(x.shape[0] for x in a); a=[cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h)) for x in a]
while len(a)%c: a.append(a[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[i:i+c]) for i in range(0,len(a),c)]))
