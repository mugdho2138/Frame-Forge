import numpy as np, soundfile as sf; from scipy.signal import butter, sosfilt, fftconvolve; from clockwork import *
SR=48000; N=int(LEN*SR); rng=np.random.default_rng(2); L=np.zeros((N,2)); dry=np.zeros((N,2)); wet=np.zeros((N,2)); T=np.arange(N)/SR
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a,o=2: sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def put(x,s,g=1.,pan=0.,rev=.25,o=None):
    i=int((out(s) if o is None else o)*SR); x=x[:max(0,N-i)]; st=np.stack([x*np.sqrt(.5*(1-pan)),x*np.sqrt(.5*(1+pan))],1)*g*1.41; dry[i:i+len(x)]+=st; wet[i:i+len(x)]+=st*rev
env=lambda d,a,r: (lambda t: np.minimum(1,t/a)*np.exp(-t/r))(np.arange(int(d*SR))/SR)
def drum(f=52,d=1.6): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*22))/22*4))*np.exp(-t*3.4)+lp(rng.normal(size=len(t)),900)*np.exp(-t*38)*.9
def heart(): t=np.arange(int(.9*SR))/SR; b=lambda s,g: g*np.sin(2*np.pi*46*(t-s))*np.exp(-(np.maximum(t-s,0))*17)*(t>s); return b(0,1)+b(.27,.7)
def step(): e=env(.5,.002,.07); n=len(e); return lp(rng.normal(size=n),220)*e*3.2+bp(rng.normal(size=n),900,3200)*env(.5,.01,.05)*.30+np.sin(2*np.pi*58*np.arange(n)/SR)*e*.9+bp(rng.normal(size=n),3500,8000)*env(.5,.03,.06)*.08
def pluck(f,d=3.):
    n=int(d*SR); p=int(SR/f); y=np.zeros(n); y[:p]=lp(rng.normal(size=p),4200)
    for k in range(p,n,p): m=min(p,n-k); prev=y[k-p:k]; y[k:k+m]=(.996*(.5*prev+.5*np.roll(prev,1)))[:m]
    return y/np.abs(y).max()*np.minimum(1,(n-np.arange(n))/(.4*SR))
def brush(d=.55): t=np.arange(int(d*SR))/SR; return bp(rng.normal(size=len(t)),1600,6500)*np.sin(np.pi*np.minimum(1,t/d))**1.5
def scratch(d): t=np.arange(int(d*SR))/SR; return (bp(rng.normal(size=len(t)),1800,5200)*(.6+.4*np.sign(np.sin(2*np.pi*38*t+3*np.sin(t*9))))+.35*np.sin(2*np.pi*(2300+300*t)*t))*np.sin(np.pi*t/d)**.6
def creak(d): t=np.arange(int(d*SR))/SR; f=62+18*np.sin(t*2.6)+10*np.sin(t*7); ph=np.cumsum(f)/SR; return bp(((ph%1)<.06)*1.,180,1900)*np.sin(np.pi*t/d)*2.2+lp(rng.normal(size=len(t)),160)*np.sin(np.pi*t/d)*1.4
def bell(f=392,d=6.): t=np.arange(int(d*SR))/SR; return sum(g*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,g,k in ((1,1,.7),(2.76,.45,1.5),(5.4,.2,3),(.5,.5,.5)))
# air: warm valley wind, then snow wind, then calm morning
S=np.array([story(o) for o in np.arange(0,LEN+.1,.1)]); st=np.interp(T,np.arange(len(S))*.1,S); g=lambda a,b,c,d: np.interp(st,[a,b,c,d],[0,1,1,0])
nz=rng.normal(size=N); gust=.65+.35*np.sin(T*.7)*np.sin(T*.23+1); L+=np.stack([bp(nz,120,650),bp(np.roll(nz,911),120,650)],1)*(gust*(.16*g(-.3,1.5,33,35)))[:,None]; L+=np.stack([bp(nz,260,1300),bp(np.roll(nz,733),260,1300)],1)*(gust*(.15*g(35.4,38,65.5,68)+.05*g(66,68,80,81)))[:,None]
f0=55.; dr=sum(np.sin(2*np.pi*f0*r*T+p)*a for r,p,a in ((1,0,1),(1.5,1,.5),(2,.3,.35),(1.005,2,.8))); L+=(lp(dr,300)*.045*(g(0,3,31,34.6)+.7*g(36.5,40,66,69)+np.interp(st,[68,70,73,73.4],[0,1,1,0]))*(1+.9*np.interp(st,[27,33,34.8,35],[0,1,1.6,0])))[:,None]
L+=np.stack([bp(nz,900,7500),bp(np.roll(nz,577),900,7500)],1)*(.13*np.interp(st,[-20,-18.5,-1.2,0],[0,1,1,0]))[:,None]
for s in np.arange(-19.6,-.6,.21): put(np.sin(2*np.pi*rng.uniform(700,1500)*np.arange(1400)/SR)*np.exp(-np.arange(1400)/260),s+rng.uniform(0,.15),.018,rng.uniform(-.8,.8),.3)
for s,f,v in ((-19,146.8,.16),(-17.4,220.,.13),(-14.6,196.,.13),(-12.8,293.7,.12),(-7.4,233.1,.12),(-3.6,155.6,.14),(-.9,110.,.2)): put(pluck(f),s,v,rng.uniform(-.3,.3),.6)
for s in np.arange(.2,7.6,1.15): put(heart(),s,.55*(1-s/12),rev=.05)
o=out(28.8); i=0
while o<out(34.7): put(heart(),0,.35+.05*i,rev=.05,o=o); o+=1.0-.045*i; i+=1
import os; os.environ.setdefault('X','1')
K0,K1,RAMP=9.2,21.6,1.3; T_=K1-K0; vm=1/(T_-RAMP)
def ku(t): x=min(max(t-K0,0),T_); return vm*(x*x/(2*RAMP) if x<RAMP else x-RAMP/2 if x<T_-RAMP else T_-RAMP-(T_-x)**2/(2*RAMP))
KLEN=np.hypot(.15,9.35)/1.30; ts=np.arange(8.,29.,.005); ph=np.array([ku(t)*KLEN/(4*.36) for t in ts])*2
for j in np.where(np.diff(np.floor(ph))>0)[0]: t=ts[j]; near=np.interp(t,[8,11,15,19,22],[.9,.75,.6,.5,.45]); put(step(),t,.62*near,np.interp(t,[8,12,18,22],[.3,0,-.3,-.3]),.22)
for s in (5.6,30.0,38.3,46.7,55.4): put(drum(),s+.12,.75,rev=.5); put(brush(),s+.18,.34,rev=.2)
put(drum(44,2.4),35.0,.9,rev=.6); put(drum(48,2.4),69.6,1.,rev=.7); put(brush(1.1),69.6,.36,rev=.3)
put(creak(2.9),50.0,.34,.2,.4); put(creak(2.1),58.8,.36,.2,.4); put(drum(66,.9),60.9,1.,.1,.6); put(step(),60.9,.9,.1,.5); put(step(),61.12,.25,.1,.5)
for a,b in ((62.7,63.4),(63.8,64.4),(64.8,65.5)): put(scratch(b-a),a,.16,.15,.25)
for s in np.arange(66.0,68.0,.17): put(scratch(.13),s,.055,rng.uniform(-.4,.4),.4)
D3,Eb,G_,A_,Bb,D4=146.8,155.6,196.,220.,233.1,293.7
for s,f,v in ((13.2,D4,.2),(14.0,Bb,.16),(16.2,A_,.18),(17.4,G_,.15),(18.4,Eb,.18),(22.2,D3,.2),(24.4,Bb,.14),(25.4,A_,.14),(39.4,D4,.2),(40.6,Bb,.17),(42.0,A_,.17),(43.4,G_,.15),(45.0,D4,.15),(51.6,G_,.16),(52.6,A_,.17),(53.6,D4,.19),(61.0,A_,.10),(64.8,Eb,.14),(66.2,G_,.15),(67.0,A_,.16),(67.8,D4,.2),(70.0,D3,.26),(70.6,A_,.2),(71.2,D4,.22)): put(pluck(f),s,v,rng.uniform(-.3,.3),.6)
put(bell(),66.4,.07,-.2,.6)
ir=rng.normal(size=(int(2.2*SR),2))*np.exp(-np.arange(int(2.2*SR))/SR*2.6)[:,None]; ir=np.stack([lp(ir[:,c],4200) for c in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
bed=L+dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1)*.8
V=np.zeros((N,2)); Vw=np.zeros((N,2)); say={}
for k,s,g_,rv in (('g1',-17.4,.42,.06),('g2',-12.4,.42,.06),('m1',-10.4,.5,.06),('m2',-6.6,.5,.06),('m3',-3.0,.5,.10),('n97',.45,.5,.12),('stay',3.2,.62,.12),('n98',15.4,.45,.16),('n99',26.2,.5,.2),('dont',32.2,.6,.12),('boy',46.9,.55,.10),('genzo',55.3,.62,.16),('nar2',68.0,.5,.04)):
    x,sr=sf.read(f'../voices/{k}.wav'); x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x); i=int(out(s)*SR); x=x[:N-i]; V[i:i+len(x)]+=x[:,None]*g_; Vw[i:i+len(x)]+=x[:,None]*g_*rv; print(k,round(out(s),1),round(out(s)+len(x)/SR,1))
e=lp(np.abs(V[:,0]),4); duck=1-.45*np.clip(e*9,0,1); m=bed*duck[:,None]+V+np.stack([fftconvolve(Vw[:,c],ir[:,c])[:N] for c in (0,1)],1)
m*=np.interp(T,[0,.3,LEN-.8,LEN],[0,1,1,0])[:,None]; m=np.tanh(m*1.15/np.percentile(np.abs(m),99.95)*.9); sf.write('out/sound.wav',m*.92,SR); print(np.abs(m).max())
