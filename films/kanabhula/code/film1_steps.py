import sys; sys.argv=["x"]; from film1 import *
st=[]
def feet(fn,a,b,g,p):
    q=np.arange(a,b,1/30); S=[fn(x) for x in q]
    for k in("ankf","ankn"):
        y=np.array([getattr(s,k)[1] for s in S]); lo=y.min()+.018; d=y<lo
        for i in np.where(d[1:]&~d[:-1])[0]:
            if not st or min(abs(q[i+1]-z[0]) for z in st)>.18: st.append((round(float(q[i+1]),2),g,p))
feet(lambda T:stepped(T)[0],GO+.3,35.2,.10,0.); r,d=np.array([1.,0,0]),np.array([0,0,1.])
feet(lambda T:B.walk(T-78.7,r,d,HD,"walk",.9,1.)[0],78.9,80.9,.12,-.1); feet(lambda T:B.walk(T-83.6+2.3,r,d,HD,"walk",.9,1.)[0],83.9,86.4,.14,-.4)
open("film1_times.py","w").write('"""Made from film1.py: when who speaks, and when a foot comes down."""\nEND=%r\nSAY=%r\nDUR=%r\nSTEPS=%r\n'%(END,[(a,v["who"]) for a,_,v in SAY],[v["dur"] for v in V],sorted(st))); print(len(st),sorted(st)[:12])
