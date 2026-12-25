"""Draws a block story with the ray tracer in cpp/: about 8 times slower than ff.py, with soft lamp shadows. Run cpp/build.sh first (Linux)."""
import ctypes as C,cv2,numpy as np
from pathlib import Path
from blockstory import kit
lib=C.CDLL(str(Path(__file__).with_name('cpp')/'trace.so'))
PD=np.dtype([('m','f4',12),('h','f4',3),('r','f4'),('c','f4',3),('ro','f4'),('e','f4'),('s','i4'),('mat','i4'),('tex','i4')]);GD=np.dtype([('lo','f4',3),('hi','f4',3),('a','i4'),('b','i4')]);LD=np.dtype([('p','f4',3),('rad','f4'),('c','f4',3)])
v=lambda a:a.ctypes.data_as(C.c_void_p)
def render(s,W,H,spp,seed):
    p=np.array([(w[:3].ravel(),h,r,c,ro,e,cy,mt,tx) for w,h,r,c,ro,e,cy,mt,tx,_ in s.P],PD);G=[g for g in s.G if g[1]>g[0]];g=np.zeros(len(G),GD)
    for i,(a,b) in enumerate(G):
        q=p[a:b];m=q['m'].reshape(-1,3,4);e=np.einsum('nij,nj->ni',abs(m[:,:,:3]),q['h'])+.01;c=m[:,:,3];g[i]=((c-e).min(0),(c+e).max(0),a,b)
    g=g[np.argsort(np.linalg.norm((g['lo']+g['hi'])/2-s.eye,axis=1))]
    L=np.array([(a,b,c) for a,b,c in s.L],LD);top,hor,gl,gd,fog=s.sky;gd=np.array(gd)/np.linalg.norm(gd);sk=np.float32([*top,*hor,*gl,*gd,fog]);x,y,z=s.axes
    cam=np.float32([*s.eye,*x,*y,*z,s.fov,s.focus,s.ap]);o=np.empty((H,W,13),'f4');lib.render(W,H,spp,seed,v(p),v(g),len(g),v(L),len(L),v(sk),v(cam),v(kit._stack()[1]),512,v(o))
    q=np.empty((H,W,3),'f4');lib.clean.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_float];lib.clean(W,H,v(o),v(q),4,1.6);return grade(q,s.exp)
def grade(o,ex):
    H,W=o.shape[:2];q=cv2.resize(np.maximum(o-.9,0),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);b=sum(cv2.GaussianBlur(q,(0,0),H/4*k)*w for k,w in((.008,.30),(.03,.22),(.09,.14)));o=(o+cv2.resize(b,(W,H)))*ex
    o=(o*(2.51*o+.03))/(o*(2.43*o+.59)+.14);o=np.clip(o,0,1)**(1/2.2);yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype('f4');o*=(1-.20*(xx**2*.6+yy**2*.6)**1.5)[...,None];return (np.clip(o,0,1)*255).astype('u1')
