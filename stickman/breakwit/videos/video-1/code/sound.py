"""Sound mix. voice first; every effect sits on the frame where the thing happens."""
from hook import src as _s
_FT=[(_s(f),f/30) for f in range(0,1760)]
import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt
SR=48000; D=57.3; N=int(D*SR); rd=lambda f:np.frombuffer(subprocess.run(f"ffmpeg -v error -i {f} -f f32le -ac 2 -ar {SR} -",shell=True,capture_output=True).stdout,"f4").reshape(-1,2).copy()
fx=np.zeros((N,2)); bed=np.zeros((N,2)); g=np.random.default_rng(1)
def filt(x,lo=None,hi=None): 
    if lo: x=sosfilt(butter(2,lo,"high",fs=SR,output="sos"),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,"low",fs=SR,output="sos"),x,axis=0)
    return x
def rms(x): return np.sqrt(np.mean(x**2)+1e-12)
def put(x,t,db,a=.01,r=.08,to=None,pan=0,dst=None):   # db: loudness of its loudest 100 ms
    x=x.copy(); t=float(np.interp(t,[q[0] for q in _FT],[q[1] for q in _FT])) if t>0 else t
    if to: x=np.tile(x,(int(to*SR/len(x))+1,1))[:int(to*SR)]
    w=SR//10; q=np.sqrt(np.convolve((x**2).mean(1),np.ones(w)/w,"same").max()+1e-12); x*=10**(db/20)/q; n=len(x); na,nr=min(n,int(a*SR)),min(n,int(r*SR)); x[:na]*=np.linspace(0,1,na)[:,None]; x[n-nr:]*=np.linspace(1,0,nr)[:,None]; x*=np.array([1-max(0,pan),1+min(0,pan)]); i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; (fx if dst is None else dst)[i:i+len(x)]+=x
F=lambda i:rd(f"audio/fs{i}.mp3"); noise=lambda s:g.normal(0,1,(int(s*SR),2)); cut=lambda x,a,b:x[int(a*SR):int(b*SR)]
crash=F(592388); crash2=F(237375); skid=F(104026); spl=F(442773); jump=F(320330); und=F(366159); bub=F(539823); drive=F(495795); hand=F(154753); belt=F(50900); lap=F(318064); hose=F(754321); ring=F(475550); mus=rd("audio/fs387223.mp3")
def onset(x): e=np.abs(x).mean(1); e=np.convolve(e,np.ones(960)/960,"same"); return max(0,(np.argmax(e>e.max()*.35)/SR)-.03)
def thud(f=70,d=.22): t=np.arange(int(d*SR))/SR; return np.repeat((np.sin(2*np.pi*f*t*(1-.8*t))*np.exp(-t*22)+.12*g.normal(0,1,len(t))*np.exp(-t*70))[:,None],2,1)
def swish(d,lo=300,hi=2200): x=filt(noise(d),lo,hi); e=np.sin(np.linspace(0,np.pi,len(x)))**2; return x*e[:,None]
def motor(d): t=np.arange(int(d*SR))/SR; f=118+6*np.sin(t*7); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*k)/k for k in(1,2,3,5))+.25*g.normal(0,1,len(t)); return filt(np.repeat(x[:,None],2,1),90,1800)
def squeak(): t=np.arange(int(.16*SR))/SR; f=900+900*np.sin(t*np.pi/.16); return np.repeat((np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(t*np.pi/.16)**1.5)[:,None],2,1)
def bloop(f0=260,f1=640,d=.13): t=np.arange(int(d*SR))/SR; return np.repeat((np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*(t/d)**2)/SR)*np.sin(t/d*np.pi)**.7)[:,None],2,1)
o1,o2,os_=onset(crash),onset(crash2),onset(spl)
V=-19   # a normal effect; the voice sits near -16
put(cut(crash,o1,o1+1.1),0,V-3,r=.6); put(cut(spl,os_,os_+1.9),1.22,V-1,r=.9); put(cut(jump,onset(jump),onset(jump)+3),1.3,V-9,r=1.6)
put(swish(.6),3.35,V-13); put(cut(ring,0,1.3),3.62,V-15,r=.4); put(swish(.8,200,1500),3.85,V-13)
put(cut(drive,2,5.2),4.0,V-9,a=.5,r=.5); put(swish(.6,150,1100),6.3,V-13)
put(filt(cut(drive,5,9),None,700),6.4,V-10,a=.4,r=.5); put(thud(95,.12),7.0,V-9); put(thud(58,.28),8.72,V-3); put(thud(62,.2),9.48,V-4); put(thud(70,.16),9.70,V-8)
put(cut(skid,0,.95),9.62,V-9,a=.15,r=.2); put(cut(crash2,o2,o2+1.8),10.50,V-1,r=.9); put(cut(crash,o1,o1+1),10.52,V-5,r=.5); put(swish(1.5,120,700),10.9,V-12)
put(cut(spl,os_,os_+2.2),12.18,V,r=1.0); put(cut(jump,onset(jump),onset(jump)+4),12.3,V-6,r=2)
put(cut(lap,5,50),13.2,V-13,a=1.2,r=1,to=37.9,dst=bed)
put(swish(.8,200,1300),17.2,V-15); put(swish(.7,250,1700),18.6,V-14); put(swish(.7,250,1700),20.35,V-14); put(cut(ring,0,2.3),19.2,V-15,r=.3); put(swish(1.0,180,1200),21.4,V-14); put(swish(.9,180,1200),25.0,V-14)
put(cut(hand,onset(hand),onset(hand)+1.0),25.95,V-5,r=.3)
for t_ in(26.45,27.45): put(thud(80,.2),t_,V-7)
put(filt(hose,300,5000),26.1,V-15,a=.5,r=.6,to=3.0); put(swish(.5,250,1500),28.95,V-15)
for t_ in(29.55,30.02,30.5): put(filt(cut(bub,.3,.75),None,2500),t_,V-10,r=.2)
put(swish(.5,250,1500),30.45,V-15); put(filt(cut(jump,3,8),None,1400),31.2,V-13,a=1,r=.8); put(filt(hose,200,2500),31.2,V-17,a=.6,r=.6,to=4.2); put(thud(48,.35),34.79,V-6)
put(filt(cut(und,10,14.4),None,900),34.9,V-9,a=.35,r=.9); put(bub,34.95,V-12,a=.15,r=1); put(swish(.9,200,1400),38.0,V-14)
put(motor(.75),40.75,V-13,a=.05,r=.1); put(motor(.7),41.95,V-13,a=.05,r=.1); put(filt(cut(und,20,24),None,700),42.4,V-12,a=1.4,r=.8); put(thud(75,.2),45.1,V-8)
put(belt,46.98,V-5); put(thud(120,.08),48.3,V-10); put(motor(.85),48.28,V-11,a=.05,r=.1); put(squeak(),49.55,V-12); put(cut(spl,os_,os_+.8),50.05,V-13,r=.4); put(cut(jump,onset(jump),onset(jump)+1.6),50.74,V-6,r=.9)
put(cut(und,30,36.2),51.1,V-9,a=.25,r=.7); put(bub,51.4,V-14,a=.2,r=1)
for t_,d_ in((51.72,V-14),(52.25,V-12),(52.90,V-14),(53.43,V-12)): put(swish(.55,120,700),t_,d_)
put(swish(.7,100,500),53.5,V-15); put(bloop(),55.26,V-7); put(bloop(330,820,.10),55.42,V-10); put(thud(50,.3),55.5,V-12)
vo=rd("audio/voice.wav"); v=np.zeros((N,2)); v[:len(vo)]=vo[:N]
m=np.zeros((N,2)); q=mus[:N]; q=np.concatenate([q,mus])[:N]; m[:len(q)]=filt(q,45,6500); m*=10**(-31/20)/rms(m); lv=np.interp(np.arange(N)/SR,[float(np.interp(z,[q[0] for q in _FT],[q[1] for q in _FT])) for z in [0,1.2,1.9,4.2,9.2,9.45,10.0,12.2,13.8,34.7,34.85,35.4,46,51,53.4,54.4,55.4,56.4]],[1.2,1.3,1,1,.9,.25,.8,1.3,1,1.1,.2,.9,.8,1,.9,.45,.45,0]); m*=lv[:,None]
e=np.abs(vo).mean(1); env=np.zeros(N); k=int(.03*SR); b=np.convolve(e,np.ones(k)/k,"same"); env[:len(b)]=b[:N]; duck=1-.38*np.clip(np.convolve(env,np.ones(SR//8)/(SR//8),"same")/.05,0,1)
y=v+(m*duck[:,None])+bed*duck[:,None]+fx*(1-.45*(1-duck[:,None])/.38); y=np.tanh(y*1.02)/1.0; y[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
subprocess.run(f"ffmpeg -y -v error -f f32le -ac 2 -ar {SR} -i - -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 audio/mix.wav",shell=True,input=y.astype("f4").tobytes()); s=lambda a,b,z:round(20*np.log10(rms(z[int(a*SR):int(b*SR)])),1)
print("voice",s(0,55,v),"music",s(0,55,m*duck[:,None]),"fx",s(0,55,fx),"crash moment voice/fx",s(10.5,11.5,v),s(10.5,11.5,fx),"splash",s(12.2,13.2,v),s(12.2,13.2,fx))
