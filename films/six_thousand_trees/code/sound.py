"""Voice, own effects and a soft piano-like tune, all made here from numbers."""
import subprocess, wave, numpy as np
import film as m
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; n=int(m.SECONDS*SR); rng=np.random.default_rng(1); w=m.w; A,Z=m.A,m.Z
raw=subprocess.run(["ffmpeg","-v","error","-i","voice.wav","-af","loudnorm=I=-15:TP=-1.5:LRA=7","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
v=np.frombuffer(raw,"<f4"); v=np.pad(v,(0,max(0,n-len(v))))[:n]
fx=np.zeros(n+SR*6); mu=np.zeros(n+SR*6); am=np.zeros(n)
def bp(x,a,b): return sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x)
def put(b,t,x,g): i=int(max(0,t)*SR); q=x[:max(0,len(b)-i)]; b[i:i+len(q)]+=q*g
def T(d): return np.arange(int(d*SR))/SR
def whoosh(d=.9,lo=200): t=T(d); x=rng.normal(size=len(t)); u=t/d; return (bp(x,lo,lo*3.6)*(1-u)+bp(x,lo*3.4,lo*13)*u*.7)*np.sin(np.pi*u)**2.2
def pop(f=420): t=T(.12); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*38)
def thud(): t=T(.35); return np.sin(2*np.pi*(120*t-60*t*t))*np.exp(-t*16)+.5*bp(rng.normal(size=len(t)),200,1500)*np.exp(-t*40)
def chime(f,d=1.8): t=T(d); return sum(np.sin(2*np.pi*f*k*t)*a*np.exp(-t*(2.2+k)) for k,a in((1,1),(2.01,.45),(3.02,.2),(5.4,.08)))
def burner(d): t=T(d); return bp(rng.normal(size=len(t)),90,900)*np.minimum(1,np.minimum(t*5,(d-t)*3))
def car(d): t=T(d); u=np.abs(t/d-.5)*2; x=bp(rng.normal(size=len(t)),70,1100); return x*(1-u)**2.4
def bird(k):
    r=np.random.default_rng(k); out=[]
    for i in range(r.integers(2,6)): d=r.uniform(.05,.14); t=T(d); f=r.uniform(2600,4600); s=r.uniform(-9000,9000); out+=[np.sin(2*np.pi*(f*t+s*t*t))*np.sin(np.pi*t/d)**2,np.zeros(int(r.uniform(.02,.09)*SR))]
    return np.concatenate(out)
def seg(a,b,f=1.0):
    t=np.arange(n)/SR; return np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
# air: wind over the valley, water near the fall, birds by day
nz=rng.normal(size=n); wind=bp(nz,120,700)*(.7+.3*np.sin(np.arange(n)/SR*.7)); water=bp(np.roll(nz,999),500,5000)
am+=wind*.10*(1+1.4*seg(20.2,22.6,.6)+1.2*seg(73.5,83.5,1.5)+.6*seg(30,36,1)); am+=water*.10*seg(84.6,88.9,1.2)+water*.02*seg(48,60,2)
for k in range(70):
    t=rng.uniform(0,m.SECONDS)
    if not(29.6<t<36.6 or 20.6<t<22.2 or 62.6<t<65.2): put(fx,t,bird(k),rng.uniform(.010,.030))
put(fx,6.9,car(2.8),.30); put(fx,7.8,car(2.8),.30); put(fx,65.6,car(3.2),.35)
for t,g in((-.2,.13),(1.0,.15),(9.7,.10),(20.2,.20),(21.3,.16),(29.5,.13),(35.4,.13),(43.7,.10),(61.1,.15),(68.8,.08),(74.6,.10),(80.2,.09),(85.5,.07),(88.4,.08),(7.0,.10),(95.3,.09)): put(fx,t,whoosh(1.2 if g>.15 else .9),g)
for t in(12.6,14.7,71.6,72.7): put(fx,t,burner(.9),.12)
put(fx,42.33,pop(300),.22)
K=[42.6,43.3,A[12]+.35,w("হাজার",12)+.25,45.6,w("গাছ",12)+.35]; q=np.interp(np.linspace(0,1,70)**.8,np.linspace(0,1,6),K)
for i,t in enumerate(q): put(fx,t,pop(300+5*i+rng.uniform(-30,30)),.05)
for i in range(34): put(fx,52.8+i*.085,chime(880*2**(rng.choice([0,2,4,7,9,12])/12),.5),.012)
put(fx,w("রাখল",14)+.29,thud(),.42)
for i in range(5): put(fx,61.4+i*1.0,whoosh(1.0,320),.06)
for i in range(18): put(fx,w("তীরের",22)-.1+i*.16,chime(660*2**([0,2,4,7,9,12,14,16,19][i%9]/12),.6),.014)
for i,x in enumerate((0,4,7,11,14,16)): put(fx,w("হৃদয়!",20)-.05+.07*i,chime(523.25*2**(x/12),2.4),.05)
# the tune: slow felt piano in C, sadder for the grey yard, open at the heart
def note(f,d=2.6,b=1.):
    t=T(d); a=np.exp(-t*(1.1+f/900)); x=sum(np.sin(2*np.pi*f*k*(1+.0003*k*k)*t+k)*g*np.exp(-t*k*.7) for k,g in((1,1),(2,.42*b),(3,.18*b),(4,.09*b),(5,.04*b))); return x*a*np.minimum(1,t*90)*np.minimum(1,(d-t)*4)
hz=lambda p:440*2**((p-69)/12)
C_=dict(C=(48,55,64,67,72),G=(43,55,62,67,71),Am=(45,52,60,64,69),F=(41,53,60,65,69),Em=(40,52,59,64,67),Dm=(38,53,57,62,65))
prog=[(0,"Am F C G"),(22,"C G Am F"),(30,"Am Em F Dm"),(36.4,"F G Am C"),(47.6,"Am F C G"),(60.9,"F G Em Am"),(71.8,"F G C Am"),(76.3,"C G Am F"),(88.9,"F C G Am"),(97.0,"F G C C")]
beat=60/76; t=0; i=0
while t<m.SECONDS-1.6:
    s0,p=[x for x in prog if x[0]<=t+.01][-1]; ch=C_[p.split()[int((t-s0)/(beat*4))%4]]; k=int(round((t/beat)))%4; soft=.55 if 29.8<t<36.4 else 1; big=1.25 if t>76 else 1
    if k==0: put(mu,t,note(hz(ch[0]),3.4,.7),.55*soft*big)
    for j,o in((0,(1,3,2,4)[k]),(1,(3,4,3,2)[k])):
        if soft<1 and j: continue
        put(mu,t+j*beat/2,note(hz(ch[o]+(12 if t>71 and j==0 and k%2==0 else 0)),2.2,.6 if soft<1 else .9),(.30,.20)[j]*soft*big)
    t+=beat
mel=[(76.35,79),(77.1,76),(77.9,74),(78.7,72),(79.9,76),(81.1,79),(82.3,81),(83.9,79),(85.8,76),(87.3,74),(89.5,72),(91.1,76),(92.7,79),(94.3,77),(95.9,76),(97.5,74),(99.8,76),(101.0,79),(102.6,84),(104.3,84)]
for a,p in mel: put(mu,a,note(hz(p),3.2,.8),.34)
pad=np.zeros(n+SR*6)
for s0,p in prog:
    e=min([x[0] for x in prog if x[0]>s0]+[m.SECONDS]); a=s0; k=0
    while a<e:
        ch=C_[p.split()[k%4]]; d=beat*4+1.2; tt=T(d); x=sum(np.sin(2*np.pi*hz(q_)*(1+dt)*tt+q_) for q_ in ch[1:4] for dt in(-.002,.002))*np.minimum(1,np.minimum(tt/1.1,(d-tt)/1.1)); put(pad,a,x,.045 if s0<71 else .075); a+=beat*4; k+=1
ir=rng.normal(size=int(2.2*SR))*np.exp(-T(2.2)*3.2); ir=bp(ir,200,5000); ir/=np.sqrt((ir**2).sum())
mu=mu+pad; mu=mu+.38*fftconvolve(mu,ir)[:len(mu)]; wet=.22*fftconvolve(fx,ir)[:len(fx)]
fx,mu=(fx+wet)[:n]+am*.32,mu[:n]
env=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same")); duck=1-.50*np.convolve(np.clip(env/.05,0,1),np.ones(7200)/7200,"same")
mu*=.105/np.sqrt(np.mean(mu**2)); mix=v+fx*(1-.25*(1-duck))+mu*duck*.62
end=np.clip((n-np.arange(n))/(1.2*SR),0,1); mix*=end; pk=np.abs(mix).max(); mix=np.tanh(mix/.98)*.98 if pk>.9 else mix; mix*=.86/np.abs(mix).max()
with wave.open("mix.wav","wb") as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mix*32767).astype("<i2").tobytes())
r=lambda x:round(20*np.log10(np.sqrt(np.mean(x**2))+1e-9),1); print("voice",r(v),"fx",r(fx),"music",r(mu*duck*.62),"peak in",round(pk,2),m.SECONDS)
