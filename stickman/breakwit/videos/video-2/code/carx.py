import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,os.path.abspath(HERE+"/../../../engine"))
import numpy as np, types
import ctypes
class Fake:
    def __getattr__(s,n):
        f=lambda *a,**k:None; return type("F",(),{"__call__":lambda s,*a,**k:None,"restype":None,"argtypes":None})()
ctypes.CDLL=lambda *a,**k:Fake()
try:
    import pyoidn
except Exception: sys.modules["pyoidn"]=types.SimpleNamespace(denoise=None)
from realcar import *
w=World(); car(w,(0,0,0),np.eye(3),dmg=0,crack=False,bag=False,paint="8d1420",lamps=(0,0))
p=np.concatenate(w.p); f=np.concatenate(w.f); mi=np.concatenate(w.mi); hd=np.concatenate(w.hid)
print(p.shape,f.shape,mi.shape,len(w.m),p.min(0),p.max(0)); print(set(int(m[5]) for m in w.m))
np.savez("tex/car.npz",p=p.astype("f4"),f=f[hd==0].astype("i4"),mi=mi[hd==0].astype("i4"),m=np.array(w.m,"f4"))
