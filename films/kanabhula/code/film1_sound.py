"""The sound of the first film: python film1_sound.py DIR  -> DIR/sound.wav
Voices at their times, the caller of the night far away and doubled; below them real recordings (DIR/sfx/NAME.wav) and, where
one is missing, a made one. Everything under a voice steps back while somebody speaks. The rain is heard two seconds before Dhaka is seen."""
import sys, wave, json, subprocess, numpy as np
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
import film1_times as F
SR=44100; D=Path(sys.argv[1]); VO=Path(__file__).resolve().parents[1]/"voices"; T=F.END; N=int(T*SR); t=np.arange(N)/SR; r=np.random.default_rng(3); out=np.zeros((N,2)); vo=np.zeros((N,2))
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],"band",fs=SR,output="sos"),x); lp=lambda x,b,o=2:sosfilt(butter(o,b,"low",fs=SR,output="sos"),x); hp=lambda x,b,o=2:sosfilt(butter(o,b,"high",fs=SR,output="sos"),x)
unit=lambda x:x/(np.abs(x).max()+1e-9)
def env(*k): a=np.array(k,float); return np.interp(t,a[:,0],a[:,1])
def load(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,"<f4").astype(float)
def at(B_,t0,x,g=1,pan=0.0):
    i=int(t0*SR); n=min(len(x),N-i)
    if n>0: B_[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.41; B_[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.41
def sfx(n): p=D/"sfx"/f"{n}.wav"; return load(p) if p.exists() and p.stat().st_size>5000 else None
def norm(x,v=.1): return x*v/(np.sqrt((x**2).mean())+1e-9)
def bed(name,e,g,made):
    """A recording without end: laid over itself with long joins, loudness evened."""
    x=sfx(name); x=made() if x is None else x; x=norm(hp(x,60)); x=np.clip(x,-.6,.6); L=len(x); c=min(int(1.6*SR),L//3); w=np.ones(L); w[:c]=np.sin(np.linspace(0,np.pi/2,c)); w[-c:]=np.cos(np.linspace(0,np.pi/2,c)); o=np.zeros((N+2*L,2)); k=0
    while k<N: o[k:k+L,0]+=x*w; j=k+(L-c)//2; o[j:j+L,1]+=x*w; k+=L-c
    out[:]+=(o[L//2:L//2+N]*.85+o[L//2:L//2+N,::-1]*.35)*(g*e)[:,None]
def hit(f0,f1,d,n=0): m=int(d*SR); q=np.arange(m)/SR; f=f1+(f0-f1)*np.exp(-q*9); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*3.2/d)+n*lp(r.normal(0,1,m),300)*np.exp(-q*12)
W=lambda s=9.0:r.normal(0,1,int(s*SR))
night=env((0,0),(1.2,1),(20,1),(23.6,.5),(25,0),(103.2,0),(104.6,.8),(110,.8),(111.2,0),(T,0)); day=env((0,0),(24.2,0),(25.6,1),(34.4,1),(35.6,0),(T,0)); yard=env((0,0),(34.3,0),(35.6,1),(86,1),(89.6,0),(T,0))
bed("crickets",env((0,0),(1.2,1),(2.2,.35),(5.6,.6),(9,.25),(12,.2),(15,.6),(19,.7),(22,0),(103.2,0),(105,.35),(110,.35),(111.2,0),(T,0)),.30,lambda:bp(W(),3800,4600)*(np.sin(np.arange(9*SR)/SR*2*np.pi*14)>0))
bed("wind",night,.34,lambda:bp(W(),90,500)); bed("drone",env((0,.3),(3,.6),(9,.8),(13,1),(16,.5),(21.4,1),(24,.4),(25,0),(69,0),(74.5,.25),(78,0),(104,0),(105.8,.9),(109,.5),(111,0),(T,0)),.42,lambda:lp(W(),90))
bed("birds",day+.85*yard,.27,lambda:bp(W(),2500,5000)*.3); out+= (norm(bp(r.normal(0,1,N),200,1200),.012)*(day+yard*1.4))[:,None]
def rainmade():
    """Rain as it really sounds: a soft even hiss of thousands of far drops, and near drops one by one on leaves and sill."""
    n=int(12*SR); x=norm(bp(r.normal(0,1,n),900,9000,1),.05)+norm(bp(r.normal(0,1,n),300,1500,1),.018)
    for k in r.uniform(0,11.9,900): m=int(r.uniform(.004,.016)*SR); q=np.arange(m)/SR; f=r.uniform(1400,5200); i=int(k*SR); x[i:i+m]+=np.sin(2*np.pi*f*q)*np.exp(-q*r.uniform(250,600))*r.lognormal(-3.6,.6)
    return x
def rain():
    """The recording (chosen with rain_check.py: an even hiss, no rumble, no beat) over the made drops, so that no join is heard."""
    m=norm(rainmade()); x=sfx("rain")
    if x is None: return m
    x=norm(hp(x,250)); c=int(.8*SR); w=np.ones(len(x)); w[:c]=np.sin(np.linspace(0,np.pi/2,c)); w[-c:]=np.cos(np.linspace(0,np.pi/2,c)); o=np.zeros(len(m)+len(x)); k=0
    while k<len(m): o[k:k+len(x)]+=x*w; k+=len(x)-c
    return o[:len(m)]+.45*m
bed("rainfall",env((0,0),(91.2,0),(94.6,1),(99.4,.8),(101.2,0),(T,0)),.30,rain); bed("city",env((0,0),(109.4,0),(111.4,.8),(118.8,.8),(120.8,0),(T,0)),.30,lambda:lp(W(),500)); bed("crowd",env((0,0),(109.8,0),(111.4,1),(118.8,1),(120.8,0),(T,0)),.20,lambda:bp(W(),300,1500))
h=sfx("heart"); h=hit(62,46,.22) if h is None else h; h=unit(h)
for k in((5.4,.30),(9.0,.42),(107.0,.36)): at(out,k[0],h,k[1])
bo=sfx("boom"); bo=hit(120,31,3.4,2.0) if bo is None else np.pad(unit(bo),(0,SR*2))+.8*np.pad(hit(90,31,3.0,.5),(0,max(0,len(bo)+2*SR-3*SR)))[:len(bo)+2*SR] if len(bo)>SR else hit(120,31,3.4,2)
at(out,21.0,unit(bo),.80); at(out,19.3,unit(bp(W(1.8),200,1800))*np.linspace(0,1,int(1.8*SR))**3,.16); at(out,90.7,hit(70,36,2.4),.34); at(out,23.7,unit(bp(W(1.8),900,6000))*np.sin(np.linspace(0,np.pi,int(1.8*SR)))**2,.05)
def step(): m=int(.13*SR); q=np.arange(m)/SR; return unit(lp(r.normal(0,1,m),300))*np.exp(-q*42)+.35*unit(bp(r.normal(0,1,m),1500,5000))*np.exp(-q*30)
for a,g,p in F.STEPS: at(out,a,step(),g,p)
pc=sfx("paper"); 
if pc is not None: at(out,100.9,unit(pc),.10,-.2)
# ---- voices
m=int(2.6*SR); q=np.arange(m)/SR; IR=np.stack([lp(np.random.default_rng(s).normal(0,1,m),2600)*np.exp(-q*2.4) for s in(1,2)],1); IR/=np.sqrt((IR**2).sum(0))
sm=np.random.default_rng(5).normal(0,1,int(.25*SR))*np.exp(-np.arange(int(.25*SR))/SR*22); sm/=np.sqrt((sm**2).sum())
for i,(a,w) in enumerate(F.SAY):
    x=load(VO/f"{i:02d}.wav")
    if w=="G":
        pan={0:-.55,2:.55,17:.15}[i]; far=i==17; x=np.pad(x,(0,m)); y=lp(hp(x,170),2400 if far else 4200); y=y+.30*np.roll(y,int(.031*SR)); at(vo,a,y,.55 if far else .95,pan); wet=np.stack([fftconvolve(y,IR[:,c])[:len(y)] for c in(0,1)],1); j=int(a*SR); e=min(len(wet),N-j); vo[j:j+e]+=wet[:e]*(.42 if far else .30)
    else:
        at(vo,a,hp(x,70),1.0,{"B":.10,"S":-.10}.get(w,0))
        if w!="N": at(vo,a,fftconvolve(x,sm)[:len(x)],.10)
g0=load(VO/"00.wav"); g0=np.pad(g0[:int(1.0*SR)],(0,m)); y=lp(hp(g0,300),2600)
for c in(0,1): z=fftconvolve(y,IR[:,c])[:len(y)]; j=int(22.4*SR); e=min(len(z),N-j); vo[j:j+e,c]+=.35*z[:e]
lv=np.abs(vo).max(1); w=int(.12*SR); lv=np.convolve(lv,np.ones(w)/w,"same"); d=1-.50*np.clip(lv/.10,0,1); d=np.convolve(d,np.ones(int(.25*SR))/int(.25*SR),"same")
mix=out*d[:,None]*.62+vo*1.25; mix*=env((0,0),(.6,1),(119.4,1),(T-.1,0))[:,None]; mix=np.tanh(mix*1.05); f=wave.open(str(D/"mix.wav"),"wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix,-1,1)*32767).astype("<i2").tobytes()); f.close()
subprocess.run(["ffmpeg","-y","-v","error","-i",str(D/"mix.wav"),"-af","loudnorm=I=-15:TP=-1.5:LRA=13","-ar","48000",str(D/"sound.wav")],check=True)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for i,(a,w_) in enumerate(F.SAY): b=slice(int(a*SR),int((a+F.DUR[i])*SR)); print(i,w_,"voice",round(rms(vo[b]*1.25),1),"below",round(rms((out*d[:,None]*.62)[b]),1))
print("beds:",[p.stem for p in (D/"sfx").glob("*.wav")] if (D/"sfx").exists() else "made")
