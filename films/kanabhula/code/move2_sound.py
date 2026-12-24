"""Everything one hears in the movement film, made from nothing: wind, water, breath, steps, birds, the low hit under the title. No voices."""
import sys, numpy as np, wave
from scipy.signal import butter, sosfilt
SR=44100; T=63.5; N=int(T*SR); r=np.random.default_rng(3); t=np.arange(N)/SR; out=np.zeros((N,2))
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],"band",fs=SR,output="sos"),x); lp=lambda x,b,o=2:sosfilt(butter(o,b,"low",fs=SR,output="sos"),x)
def env(*k): a=np.array(k,float); return np.interp(t,a[:,0],a[:,1])
slow=lambda f,s:(lambda q:q/np.abs(q).max())(np.interp(t,np.arange(0,T+1/f,1/f),np.random.default_rng(s).normal(0,1,len(np.arange(0,T+1/f,1/f)))))
def add(x,g=1,pan=0.0): out[:,0]+=x*g*np.sqrt((1-pan)/2)*1.41; out[:,1]+=x*g*np.sqrt((1+pan)/2)*1.41
def at(t0,x,g=1,pan=0.0):
    i=int(t0*SR); n=min(len(x),N-i)
    if n>0: out[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.41; out[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.41
unit=lambda x:x/np.abs(x).max(); w=lambda:r.normal(0,1,N)
night=env((0,0),(.6,1),(20,1),(23.6,.7),(25,0),(T,0)); day=env((0,0),(24.2,0),(26,1),(53.4,1),(54.2,.16),(54.8,.16),(55.8,1),(62.3,1),(T,0)); beel=env((0,0),(42.6,0),(43.6,1),(53.2,1),(54.2,.1),(54.6,0),(T,0))
add(unit(bp(w(),90,420))*(.65+.35*slow(.4,1))*night,.30,-.3); add(unit(bp(w(),420,1000))*np.clip(slow(.5,2),0,1)**2*night,.16,.5); add(unit(lp(w(),70))*night,.20)
add(unit(bp(w(),250,1500))*(.6+.4*slow(.5,5))*day,.055,.3)
wat=unit(bp(w(),300,1100))*np.clip(np.sin(2*np.pi*.42*t+2*slow(.3,7)),0,1)**4; add(wat*(night*.5+beel*1.3),.10,-.4)
drone=sum(np.sin(2*np.pi*f*t+p)*(1+.2*np.sin(2*np.pi*.13*t+p)) for f,p in((55,0),(58.3,1),(82.4,2)))/3; add(drone*env((0,.2),(3,.5),(9,.8),(13,1),(16,.6),(21.4,1),(23.5,.5),(25,0),(T,0)),.13)
def hit(f0,f1,d,n=.0): m=int(d*SR); q=np.arange(m)/SR; f=f1+(f0-f1)*np.exp(-q*9); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*3.2/d)+n*lp(r.normal(0,1,m),300)*np.exp(-q*12)
for k in np.arange(.8,20,1.06): at(k,hit(62,46,.22),.20*np.interp(k,[0,9,14,20],[.4,.8,1,.4])); at(k+.24,hit(58,44,.18),.12*np.interp(k,[0,9,14,20],[.4,.8,1,.4]))
def breath(d,a,b): m=int(d*SR); q=np.linspace(0,1,m); return unit(bp(r.normal(0,1,m),a,b))*np.sin(np.pi*q)**1.5
for k in np.arange(0,17,3.4): at(k+.2,breath(1.0,900,2600),.035); at(k+1.55,breath(1.3,500,1700),.055)
for k,p in((9.6,-.8),(10.3,-.75),(11.0,-.55),(11.7,-.1),(12.4,.4),(13.1,.75),(14.4,.85)): m=int(.32*SR); q=np.arange(m)/SR; at(k,unit(bp(r.normal(0,1,m),700,3200))*np.minimum(q*30,1)*np.exp(-q*13),.11,p)
at(19.6,unit(bp(r.normal(0,1,int(2.1*SR)),200,1800))*np.linspace(0,1,int(2.1*SR))**3,.24); at(21.65,hit(120,31,3.4,2.0),.75); at(21.65,unit(lp(r.normal(0,1,int(2.6*SR)),500))*np.exp(-np.arange(int(2.6*SR))/SR*2),.25)
at(23.6,unit(bp(r.normal(0,1,int(1.8*SR)),900,6000))*np.sin(np.linspace(0,np.pi,int(1.8*SR)))**2,.06)
def bird(kind,seed):
    q=np.random.default_rng(seed); o=[]
    for _ in range(q.integers(2,6)):
        d=q.uniform(.05,.13) if kind else .22; m=int(d*SR); u=np.linspace(0,1,m); f=(q.uniform(2600,4200)*(1+.22*np.sin(np.pi*u*q.uniform(.8,2)))) if kind else 620-90*u; o+= [np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u)**1.2,np.zeros(int(q.uniform(.04,.15)*SR))]
    return np.concatenate(o)
k=25.9; n=0
while k<62: at(k,bird(n%4>0,n),.026 if n%4 else .03,r.uniform(-.9,.9)); k+=r.uniform(.5,1.7)*(2.2 if 53<k<55 else 1); n+=1
def step(g=1,soft=False): m=int(.13*SR); q=np.arange(m)/SR; return g*(unit(lp(r.normal(0,1,m),260))*np.exp(-q*42)+(.25 if not soft else .5)*unit(bp(r.normal(0,1,m),1800,5200))*np.exp(-q*30))
import move2 as M
def feet(fn,t0,t1,g,pan=0.0):
    """A step sounds when a foot comes down in the picture."""
    q=np.arange(t0,t1,1/30); S=[fn(x) for x in q]
    for a in("ankf","ankn"):
        y=np.array([getattr(s,a)[1] for s in S]); d=y<.075
        for i in np.where(d[1:]&~d[:-1])[0]: at(q[i+1],step(1),g,pan)
v=80.0; run=lambda t0:(lambda x:M.run_pose((x-t0)*M.RATE,0)[0]); feet(run(M.T_S),M.T_S+.1,32.6,.20); feet(run(M.T_S),33.15,35,.20)
for a,g,p in((M.T_R,.10,-.4),(M.T_M,.08,-.6),(M.T_T,.05,-.8)): feet(run(a),a+.1,a+3.8,g,p)
at(33.1,hit(110,60,.25,1.5),.30); R,C_=np.array([1.,0,0]),np.array([0,0,1.]); feet(lambda x:M.walker(x,R,C_)[0],41.9,45.7,.11)
def ys(x): i,j,_=M.B._loop("walk"); q=i+(x-M.W0)*28; q=i+(q-i)%(j-i); return M.seen("walk",q,0,.6)
feet(ys,M.W0+.1,M.W0+M.YT,.10)
for k,g in((26.75,.07),(27.05,.09),(59.15,.10),(59.35,.07)): m=int(.28*SR); at(k,unit(bp(r.normal(0,1,m),1200,6500))*np.sin(np.linspace(0,np.pi,m))**2,g)
m=int(1.1*SR); at(42.65,unit(bp(r.normal(0,1,m),120,900))*np.sin(np.linspace(0,np.pi,m))**2,.13)
for k in(53.6,54.35,55.1): at(k,hit(62,46,.22),.22); at(k+.22,hit(58,44,.18),.13)
warm=sum(np.sin(2*np.pi*f*t)*g for f,g in((196,1),(246.9,.7),(293.7,.8),(392,.35)))/3*(1+.1*np.sin(2*np.pi*4.6*t)); add(lp(warm,900)*env((0,0),(57.5,0),(60,1),(62.4,.8),(T,0)),.055)
out*=np.minimum(1,(T-t)/.6)[:,None]; out=np.tanh(out/np.abs(out).max()*1.5); out*=.85/np.abs(out).max(); f=wave.open(sys.argv[1],"wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype("<i2").tobytes()); f.close(); print("sound",out.shape[0]/SR)
