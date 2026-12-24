"""Measures what the eye misses, without a render: python opening_check.py
Heights, one level ground, feet on it, faces free of arms and of other people, heads inside the picture."""
import numpy as np
from places import *
from stickman.cinema.world import look, persp
import opening as OPEN
bad=0
for n in range(8,16):
    OPEN.SEEN.clear(); p=OPEN.SHOTS[n-1](); V=persp(p.fov,16/9)@look(p.eye,p.at); e=np.array(p.eye); R=[]
    def scr(q): v=V@np.array([*q,1.0]); return np.array([(v[0]/v[3]+1)*960,(1-v[1]/v[3])*540])
    for name,S,at in OPEN.SEEN:
        z=PEOPLE[name].look.size; top=(S.neck[1]+.45)*z; d=np.hypot(e[0]-at[0],e[2]-at[2]); r=np.array([(e[2]-at[2])/d,0,-(e[0]-at[0])/d]); P=lambda q:np.array(at)+r*q[0]*z+[0,q[1]*z,0]; hc=(S.neck[0],S.neck[1]+.19); c=scr(P(hc)); rad=abs(scr(P((hc[0],hc[1]+.255)))[1]-c[1]); R.append((name,S,at,top,d,c,rad,scr(P((0,S.neck[1]+.45)))[1],hc))
        for lab,j,w,front in(("near",S.eln,S.wrn,1),("far",S.elf,S.wrf,0)):
            if not front: continue
            m=min(np.hypot(*(np.array(j)*(1-t)+np.array(w)*t-hc)) for t in np.linspace(0,1.15,24))
            if m<.215: print(f"  {n}: {name}: the {lab} arm crosses the face ({m:.2f})"); bad+=1
        if c[1]-rad*1.25<0 or not 60<c[0]<1860: print(f"  {n}: {name}: head leaves the picture"); bad+=1
    for a in R:
        for b in R:
            if a is not b and b[4]<a[4] and np.hypot(*(a[5]-b[5]))<(a[6]+b[6])*.92: print(f"  {n}: {b[0]} covers the face of {a[0]}"); bad+=1
        if a[0] in("sajib_blind","sajib_untie"):   # the loose ends of the gamcha
            sd=-1 if a[1].turn>=0 else 1
            for u in(.36,.48,.58):
                q=a[5]+[sd*u/.255*a[6],0]
                for b in R:
                    if a is not b and a[4]<b[4] and np.hypot(*(q-b[5]))<b[6]*.80: print(f"  {n}: the gamcha hangs over the face of {b[0]}"); bad+=1; break
    print(n,"  ".join(f"{a[0]} {a[3]:.2f} m, ground {a[2][1]:+.2f}, head {2*a[6]:.0f}px at {a[7]:.0f}" for a in R))
    f=[a for a in R if not a[0].startswith("baba")]
    if len(f)>1 and n!=15:
        h=[a[6] for a in f]; t=[a[2][1] for a in f]
        if max(h)/min(h)>1.16: print(f"  {n}: heads differ by {max(h)/min(h):.2f}: friends look like children"); bad+=1
        if n!=10 and max(t)-min(t)>.08: print(f"  {n}: the ground differs by {max(t)-min(t):.2f} m"); bad+=1
print("ready" if not bad else f"{bad} faults")
