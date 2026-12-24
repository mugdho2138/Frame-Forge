"""Follows heads, hands and feet of everybody through every frame, without drawing: python move2_check.py [fps]"""
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
import move2 as m, numpy as np
from stickman.cinema.world import look, persp
m.draw_skel=lambda *a,**k:np.zeros((8,8,4),"u1"); m.huddle=lambda *a,**k:np.zeros((8,8,4),"u1")
fps=int(sys.argv[1]) if len(sys.argv)>1 else 15; bad=0
for a,b,sc in m.SC:
    if sc is m.night_scene: continue
    m.KEEP.clear(); tr={}; cam=[]
    for i in range(int(a*fps)+1,int(min(b,m.END)*fps)):
        t=i/fps; m.SEEN.clear(); p=sc(t); VP=persp(p.fov,16/9)@look(np.array(p.eye,float),p.at); V=look(np.array(p.eye,float),p.at); r=np.array([V[0,0],0,V[0,2]]); cam.append((t,*p.eye,*p.at))
        def scr(at,q): w=np.array(at)+r*q[0]+[0,q[1],0]; c=VP@np.array([*w,1]); return c[:2]/c[3]*[320,180]
        for n,S,at in m.SEEN:
            n="sajib" if n in("","_sajib","sajib_untie") else n; tr.setdefault(n,[]).append((t,S.turn,at[0]+S.neck[0]*r[0],at[1]+S.neck[1],S.wrn[0]-S.shn[0],S.wrn[1],S.ankf[0]+at[0],S.ankf[1],S.ankn[0]+at[0],S.ankn[1],*scr(at,(S.neck[0],S.neck[1]+.2))))
    for n,q in tr.items():
        q=np.array(q); d=np.diff(q,axis=0); dd=np.diff(d,axis=0); s=np.sign(q[:,1]); f=np.where(s[1:]!=s[:-1])[0]
        print(sc.__name__,n,"turn",q[:,1].min().round(2),q[:,1].max().round(2),"TURN SIGN CHANGES at" if len(f) else "", q[f,0].round(2) if len(f) else "")
        for c,nm,lim in((2,"head x",.05),(3,"head y",.05),(4,"hand x",.16),(5,"hand y",.16),(1,"turn",.12),(10,"screen x",9),(11,"screen y",9)):
            j=np.where(np.abs(dd[:,c])>lim*15/fps)[0]
            if len(j): bad+=1; print("   jerk",nm,[(round(q[k+1,0],2),round(dd[k,c],3)) for k in j][:9])
    c=np.array(cam); dx=c[:,1:4]-c[:,4:7]; h=np.degrees(np.unwrap(np.arctan2(dx[:,0],dx[:,2]))); print("  camera: turning at most",round(np.abs(np.diff(h)).max()*fps,1),"deg/s, jerk of the eye",round(np.abs(np.diff(c[:,1:4],n=2,axis=0)).max(),4))
print("remarks:",bad)
