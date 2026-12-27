from hook import src
TM={f:src(f) for f in range(112,170)}
import sys; sys.argv=["movie.py","main","0","0","1","1080","1920","630","1120","1","/tmp/hqx"]; code=open("movie.py").read().split('if __name__')[0]; exec(code)
cap={}; _p=B.put
def put_(n,*a,**k):
    if n=="phone": cap["ph"]=a[:3]
    return _p(n,*a,**k)
B.put=put_
class Stop(Exception): pass
def show(c,*a,**k): cap["c"]=c; raise Stop
for f,t in TM.items():
    cap.pop("ph",None)
    try: frame(t)
    except Stop: pass
    if "ph" not in cap: continue
    c=cap["c"]; ph,PHR,ps=cap["ph"]; json.dump([[float(v) for v in c.proj(tuple(np.array(ph)+PHR@np.array((x_,y_,.0132))*ps),W,H)[:2]] for x_,y_ in((-.080,.169),(.080,.169),(.080,-.169),(-.080,-.169))],open(f"/tmp/F/hq/{f:05d}.json","w")); B.used=set()
print("quads")
