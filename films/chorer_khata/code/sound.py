"""Voice, own effects and a quiet plucked tune, all made here from numbers."""
import subprocess, wave, numpy as np
import film as m
from scipy.signal import butter, sosfilt
SR=48000; n=int(m.SECONDS*SR); rng=np.random.default_rng(1)
raw=subprocess.run(["ffmpeg","-v","error","-i","voice.wav","-af","loudnorm=I=-15:TP=-1.5:LRA=7","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
v=np.frombuffer(raw,"<f4"); v=np.pad(v,(0,max(0,n-len(v))))[:n]
fx=np.zeros(n+SR*3); mu=np.zeros(n+SR*3)
def bp(x,a,b): return sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x)
def put(b,t,x,g): i=int(max(0,t)*SR); b[i:i+len(x)]+=x[:max(0,len(b)-i)]*g
def T(d): return np.arange(int(d*SR))/SR
def whoosh(d=.7):
    t=T(d); x=rng.normal(size=len(t)); u=t/d; a=bp(x,250,900); b=bp(x,900,3800); return (a*(1-u)+b*u*.8)*np.sin(np.pi*u)**2.2
def pop(f=520): t=T(.12); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*38)
def knock(): t=T(.22); return (np.sin(2*np.pi*165*t)*np.exp(-t*34)+.6*np.sin(2*np.pi*320*t)*np.exp(-t*55)+.5*bp(rng.normal(size=len(t)),600,2600)*np.exp(-t*90))
def bang(): t=T(.7); return np.sin(2*np.pi*(95*t-35*t*t))*np.exp(-t*8)+.9*bp(rng.normal(size=len(t)),150,1800)*np.exp(-t*13)
def ring():
    t=T(.75); return (np.sin(2*np.pi*880*t)+np.sin(2*np.pi*1108*t))*.5*(np.sin(2*np.pi*11*t)>0)*np.minimum(1,(.75-t)*20)
def shutter(): t=T(.10); x=bp(rng.normal(size=len(t)),1800,7000); return x*(np.exp(-t*160)+.8*np.exp(-np.maximum(0,t-.045)*160)*(t>.045))
def bell():
    t=T(.8); return sum(np.sin(2*np.pi*f*t)*q for f,q in((2100,1),(3160,.5),(4400,.3)))*(np.sin(2*np.pi*16*t)>-.2)*np.exp(-t*2.5)*.4
def sizzle(d): t=T(d); return bp(rng.normal(size=len(t)),2500,9000)*(.6+.4*rng.random(len(t))**6*3)*np.minimum(1,np.minimum(t*3,(d-t)*3))
def pluck(f,d=.5,b=.5):
    N=int(SR/f); x=rng.uniform(-1,1,N); x=np.convolve(np.r_[x,x],np.ones(6)/6,"same")[:N]; out=np.empty(int(d*SR)); i=0
    while i<len(out):
        k=min(N,len(out)-i); out[i:i+k]=x[:k]; x=.5*(x+np.roll(x,1))*.985; i+=N
    return out*np.minimum(1,(d-np.arange(len(out))/SR)*12)
A,Z,w=m.A,m.Z,m.w
for t in (m.HA[2]-.05,m.HZ[2]+.15,Z[0]-.05,Z[1]+.02,w("হ্যাক",3)-.42,Z[4]+.05,Z[6]+.0,Z[8]+.0,Z[9]+.05,A[14]+.25,A[15]-.25,Z[15]+.0,A[18]-.10,Z[19]-.2,m.OPEN+.15,Z[25]+.0,A[27]-.12): put(fx,t,whoosh(),.15)
def tick(f=2600): t=T(.03); return np.sin(2*np.pi*f*t)*np.exp(-t*190)
def ting(): t=T(.7); return (np.sin(2*np.pi*3100*t)+.6*np.sin(2*np.pi*4650*t))*np.exp(-t*7)
def rustle(d=.8): t=T(d); return bp(rng.normal(size=len(t)),1500,8000)*(rng.random(len(t)//2400+1).repeat(2400)[:len(t)])*np.sin(np.pi*t/d)
def drone(d): t=T(d); return (np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*58.3*t)+.3*np.sin(2*np.pi*110.6*t))*np.minimum(1,np.minimum(t*3,(d-t)*5))
for x in m.KH: put(fx,x-.01,knock(),.55)
put(fx,.05,drone(m.HA[2]-.1),.075)
for i in range(9): put(fx,m.HA[1]+.1+.5*i,tick(2100 if i%2 else 2600),.05)
for i in range(16): put(fx,m.HA[2]+.15+.06*i,tick(3000-90*i),.07)          # the clock runs back
for i in range(22): put(fx,Z[15]-.1+.065*i,tick(1800+60*i),.06)            # and forward
for i in range(6): put(fx,Z[15]+.05+.19*i,pop(360+45*i),.12)
for i in range(9): put(fx,w("হ্যাক",3)+.12+.035*i,pop(700+rng.integers(0,500)),.045)
for q,g in ((.62,.16),(1.05,.09),(1.30,.05)): put(fx,w("তেরো",8)+.05+q,ting(),g)
put(fx,A[9]+1.17,bang(),.16); put(fx,A[9]+1.75,ting(),.05)
put(fx,m.OPEN+.30,rustle(1.1),.10)
for i,x in enumerate(("রাকিব","নুসরাত","তানভীর","মিম","সাদিয়া")): put(fx,w(x,1)+(.12 if i==4 else 0),pop(430+60*i),.16)
put(fx,Z[2]+.02,ring(),.045); put(fx,w("পোস্ট",6)-.02,shutter(),.35)
for i in range(6): put(fx,w("ফেসবুকে",6)+.17*i,pop(760+50*i),.05)
put(fx,A[9]+.38,bell(),.09); put(fx,A[10]-.1,sizzle(A[15]-A[10]+.3),.022)
for x in m.KN: put(fx,x-.01,knock(),.50)
put(fx,m.OPEN,bang(),.55); put(fx,w("নিজে,",22),pop(600),.12)
put(fx,A[24]-.05,sizzle(1.3),.03)
# the tune: a sly walking bass with off-beat plucks, silent before the knock, bright at the end
hz=lambda k:440*2**((k-69)/12); beat=60/112
bass=[45,52,48,52, 45,52,47,44]; top=[(69,72),(69,76),(67,72),(68,71)]
hat=lambda: bp(rng.normal(size=1900),6000,14000)*np.exp(-np.arange(1900)/SR*120)
i=0;t=A[0]-.02
while t<m.SECONDS-1.0:
    quiet=A[17]-.2<t<A[21]; glad=t>A[26]-.2
    if not quiet:
        put(mu,t+beat/2,hat(),.10)
        if i%4==0: put(mu,t,pluck(hz(33),.5),.45)
        b=([48,55,52,55,53,57,55,50] if glad else bass)[i%8]; put(mu,t,pluck(hz(b),.42),.55)
        a,c=([(72,76),(76,79),(72,77),(71,74)] if glad else top)[(i//2)%4]
        for q in(a,c): put(mu,t+beat/2,pluck(hz(q),.20),.20)
    elif i%4==0: put(mu,t,pluck(hz(33),1.3),.5)
    i+=1;t+=beat
fx,mu=fx[:n],mu[:n]
env=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same")); duck=1-.45*np.clip(env/.06,0,1)
mix=v+fx+mu*duck*.20
end=np.clip((n-np.arange(n))/(.5*SR),0,1); mix*=np.minimum(1,end)
pk=np.abs(mix).max(); mix=np.tanh(mix*1.0/.98)*.98 if pk>.9 else mix; mix*=.86/np.abs(mix).max()
with wave.open("mix.wav","wb") as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mix*32767).astype("<i2").tobytes())
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9); print("voice",r(v),"fx",r(fx),"music",r(mu*duck*.19),"peak in",pk)
