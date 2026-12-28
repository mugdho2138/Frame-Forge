import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np,subprocess; from scipy.signal import butter,sosfilt
SR=48000; D=54.7; N=int(D*SR); g=np.random.default_rng(3)
rd=lambda f:np.frombuffer(subprocess.run(f"ffmpeg -v error -i {f} -f f32le -ac 2 -ar {SR} -",shell=True,capture_output=True).stdout,"f4").reshape(-1,2).copy()
fx=np.zeros((N,2)); bed=np.zeros((N,2))
def filt(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,"high",fs=SR,output="sos"),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,"low",fs=SR,output="sos"),x,axis=0)
    return x
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12); noise=lambda s:g.normal(0,1,(int(s*SR),2)); st=lambda x:np.repeat(np.asarray(x)[:,None],2,1); tt=lambda d:np.arange(int(d*SR))/SR
def put(x,t,db,a=.008,r=.08,pan=0,dst=None,to=None):
    x=x.copy()
    if to: x=np.tile(x,(int(to*SR/len(x))+1,1))[:int(to*SR)]
    w=SR//10; q=np.sqrt(np.convolve((x**2).mean(1),np.ones(w)/w,"same").max()+1e-12); x*=10**(db/20)/q; n=len(x); na,nr=min(n,int(a*SR)),min(n,int(r*SR)); x[:na]*=np.linspace(0,1,na)[:,None]; x[n-nr:]*=np.linspace(1,0,nr)[:,None]; x*=np.array([1-max(0,pan),1+min(0,pan)]); i=int(t*SR); x=x[:N-i]; (fx if dst is None else dst)[i:i+len(x)]+=x
def thud(f=60,d=.3): t=tt(d); return st(np.sin(2*np.pi*f*t*(1-.6*t))*np.exp(-t*16)+.10*g.normal(0,1,len(t))*np.exp(-t*60))
def boom(d=2.2): t=tt(d); return st(np.sin(2*np.pi*np.cumsum(62*np.exp(-t*1.6)+30)/SR)*np.exp(-t*1.9)+.3*sosfilt(butter(2,220,"low",fs=SR,output="sos"),g.normal(0,1,len(t)))*np.exp(-t*5))
def swish(d,lo=200,hi=1500): x=filt(noise(d),lo,hi); return x*(np.sin(np.linspace(0,np.pi,len(x)))**2)[:,None]
def step(): t=tt(.13); return filt(st(np.sin(2*np.pi*95*t)*np.exp(-t*45)+.5*g.normal(0,1,len(t))*np.exp(-t*75)),70,2600)
def rattle(d=.35): t=tt(d); x=sum(np.sin(2*np.pi*f*t+g.uniform(0,6))*g.uniform(.3,1) for f in g.uniform(1400,5200,26)); am=np.exp(-t*9)*(1+.8*np.sign(np.sin(2*np.pi*31*t))*np.exp(-t*4)); return st(x*am)
def buzz(d): t=tt(d); return st(np.sign(np.sin(2*np.pi*120*t))*.5+np.sin(2*np.pi*240*t)*.4+.25*g.normal(0,1,len(t)))
def siren(d): t=tt(d); f=640+260*np.sin(2*np.pi*.62*t); p=2*np.pi*np.cumsum(f)/SR; return filt(st(np.sin(p)+.35*np.sin(2*p)),300,2100)
def drone(d,f=55): t=tt(d); return st(sum(np.sin(2*np.pi*f*k*t*(1+.0015*i)+i)/k for i,k in enumerate((1,1,2,3,1.5)))*(1+.2*np.sin(t*.9)))
heart=rd("au/heart.mp3"); steps=rd("au/steps.mp3"); key=rd("au/key.mp3"); mus=rd("au/music.mp3"); print("music",len(mus)/SR)
V=-20
def plants(way,t0,t1,step): # the moments a foot comes down
    t=np.arange(t0,t1,1/240); w=np.array([way(x) for x in t]); k=np.floor(w/(2*step)); return t[1:][np.diff(k)>0]
for i,x in enumerate(plants(lambda t:8-max(0,1.02*(4.55-t)),0,4.5,.27)): put(step(),x,V-8,pan=(-1)**i*.12)
put(filt(noise(13.2),None,420),0,V-20,a=1,r=1,dst=bed); 
for x in plants(lambda t:9+1.32*(t-6.15),5.6,10.6,.25): put(step(),x,V-15,pan=.35)
put(boom(1.4),6.42,V-3); put(swish(1.4,120,900),5.2,V-13); put(heart,8.1,V-6,a=.4,r=.4,to=4.9); put(swish(.9,100,2200),12.25,V-6); put(boom(1.2),13.0,V-6)
put(filt(noise(4.4),2800,5200),13.2,V-28,a=.6,r=.4,dst=bed)
for a,d in((16.0,.06),(16.24,.26),(16.62,.08),(16.95,.10)): put(buzz(d),a,V-11,a=.002,r=.01)
put(thud(50,.5),17.0,V-4); put(siren(3.4),17.35,V-14,a=.5,r=.7); put(swish(1.1,120,900),19.5,V-11)
put(thud(130,.06),20.85,V-8); put(key,21.3,V-12,r=.3) if 0 else None; put(boom(1.2),21.05,V-7); put(swish(.7,150,1100),22.45,V-13)
put(drone(5,49),23.0,V-17,a=.8,r=.8,dst=bed); put(swish(1.4,120,800),25.6,V-14); put(thud(58,.6),27.35,V-1); put(rattle(.7),27.36,V-9); put(swish(.55,150,1800),27.5,V-7)
put(filt(noise(4.4),None,420),27.8,V-19,a=.3,r=.3,dst=bed)
for i,x in enumerate([28.12]+list(plants(lambda t:2.85*((t-28.05)/1.67-.08*np.sin(2*np.pi*(t-28.05)/1.67)),28.06,29.7,.33))): put(step(),x,V-6,pan=(-1)**i*.1)
for i in range(6): put(rattle(.4),29.8+i*.25,V-7-.4*(i%2))
put(rattle(.8),31.3,V-6); put(swish(.7,200,2200),31.3,V-8); put(swish(.55,150,1800),31.9,V-7); put(thud(62,.4),32.2,V-5)
put(buzz(21.6),32.3,V-37,a=.5,r=.3,dst=bed)
for x in plants(lambda t:1.92*(t-32.0)/1.75,32.25,33.6,.27): put(step(),x,V-13,pan=.2)
put(thud(140,.1),34.95,V-10); put(swish(1.6,120,900),35.1,V-13); 
k=tt(.09); put(filt(st(g.normal(0,1,len(k))*np.exp(-((k-.045)/.016)**2)),900,5200),38.38,V-7); put(heart,37.3,V-6,a=.5,r=.6,to=2.4); put(swish(.9,200,1600),39.0,V-13); put(filt(thud(170,.09),200,None),39.6,V-9)
put(swish(1.4,120,900),42.1,V-13)
for x in [42.75]+list(plants(lambda t:1.496*(t-42.55)/1.62,42.9,44.17,.25)): put(step(),x,V-9)
for i in range(17): put(filt(st(g.normal(0,1,int(.02*SR))*np.exp(-tt(.02)*260)),1200,6000),47.9+i*.13+g.uniform(-.03,.03),V-13)
put(boom(2.0),50.35,V-9,a=.5); put(swish(.95,100,2400),51.95,V-6); put(boom(1.6),52.55,V-1); put(heart,52.6,V-6,a=.1,r=.02,to=1.28); put(boom(.8),53.88,V+1,r=.4)
v0=rd("au/v.mp3")*1.0; v=np.zeros((N,2)); a,b=int(38.16*SR),int(49.3*SR)
for s,off in((v0[:a],0),(v0[a:b],.9),(v0[b:],1.4)): i=int(round((len(v0[:a]) if off==.9 else len(v0[:b]) if off==1.4 else 0)+off*SR)); s=s[:N-i].copy(); s[:200]*=np.linspace(0,1,200)[:,None]; s[-200:]*=np.linspace(1,0,200)[:,None]; v[i:i+len(s)]+=s
v=filt(v,70,None); v*=10**(-17/20)/rms(v[np.abs(v).mean(1)>.01])
x=int(.8*SR); m=mus.copy(); n=len(m); L=m[:n-x].copy(); L[:x]=L[:x]*np.linspace(0,1,x)[:,None]+m[n-x:]*np.linspace(1,0,x)[:,None]; m=np.tile(L,(int(N/len(L))+2,1))[:N]; m=filt(m,35,7000); m*=10**(-33/20)/rms(m); m*=np.interp(np.arange(N)/SR,[0,6.3,6.5,12.8,13.1,17.2,17.6,23,27.5,28,31.9,32.4,37,38.3,39.2,50,50.9,51.0,52.4,52.7,53.85,53.9],[1.1,1.1,1.5,1.7,.8,.9,1.5,1,1.1,1.6,1.7,1,1.1,.5,1,1.3,1.5,.35,.35,1.6,1.8,0])[:,None]
e=np.abs(v).mean(1); env=np.convolve(e,np.ones(6000)/6000,"same"); duck=1-.40*np.clip(env/.05,0,1); y=v+(m+bed+0)*duck[:,None]+fx*(1-.5*(1-duck)[:,None]); y[int(54.6*SR):]*=0; y=np.tanh(y*1.05)
subprocess.run(f"ffmpeg -y -v error -f f32le -ac 2 -ar {SR} -i - -af loudnorm=I=-14.5:TP=-1.5:LRA=9 -ar 48000 au/mix.wav",shell=True,input=y.astype("f4").tobytes()); print("ok",rms(v),rms(fx),rms(m))
