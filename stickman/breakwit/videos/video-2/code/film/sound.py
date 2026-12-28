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
# Every sound is a real CC0 recording from au/cc0 (see au/cc0/SOURCES.md). Camera moves make no sound.
lib=lambda n:rd(f"au/cc0/{n}.mp3")
def cut(x,a,d): return x[int(a*SR):int((a+d)*SR)].copy()
def pitch(x,k): n=int(len(x)/k); i=np.linspace(0,len(x)-1,n); return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
S={n:lib(n) for n in "step_stone step_heels fence_hits fence_shake land_feet land_body siren heart2 wind room boom_big boom_mid music_doc scratch knife door type kiss fluor".split()}; cnt={}
def turn(k,v): cnt[k]=cnt.get(k,-1)+1; return v[cnt[k]%len(v)]   # never the same take twice in a row
def step(): return pitch(cut(S["step_stone"],turn("s",(.08,.67,1.24,1.79,2.38,2.99)),.36),g.uniform(.94,1.05))
def heel(): return pitch(cut(S["step_heels"],turn("h",(1.34,2.60,1.97,5.82,3.24,6.40)),.40),g.uniform(.97,1.03))
def fence(d=.45): return pitch(cut(S["fence_hits"],turn("f",(20.81,26.78,3.69,27.23,15.21,28.07,9.39,26.35)),d),g.uniform(.95,1.05))
def land(d=.8): b=cut(S["land_feet"],.28,d); c=cut(S["land_body"],.10,d); n=min(len(b),len(c)); return b[:n]/rms(b[:n])+.35*c[:n]/rms(c[:n])
def tap(d=.22): return filt(cut(S["land_feet"],.29,d),180,None)
def beat(n,gap=.82): # one clean heartbeat, repeated at a frightened pace; a little warmth so phones can play it
    b=cut(S["heart2"],2.50,gap); w=int(.05*SR); b[-w:]*=np.linspace(1,0,w)[:,None]; b=np.tile(b,(n,1)); b/=np.abs(b).max(); return np.tanh(2.5*b)+.0
def wind(d,a=2): return filt(cut(S["wind"],a,d),60,1800)
V=-20
def plants(way,t0,t1,step): # the moments a foot comes down
    t=np.arange(t0,t1,1/240); w=np.array([way(x) for x in t]); k=np.floor(w/(2*step)); return t[1:][np.diff(k)>0]
def trap(t,t0,t1,D,a=.0,b=.5): # the same walk as walk.py
    T=t1-t0; v=D/(T-a/2-b/2); x=min(max(t-t0,0),T)
    return v*x*x/a/2 if a and x<a else v*(x-a/2) if x<=T-b else D-v*(T-x)**2/(2*b)
def lands(way,t0,t1,D,step): L=D/max(1,round(D/(2*step))); return list(plants(lambda t:way(t)+L/2,t0,t1,L/2)) # a foot lands half a step ahead of the body
walk=lambda w,t0,t1,step:plants(lambda t:w(t)+step,t0,t1,step)   # a foot lands half a step ahead of the body
for i,x in enumerate(walk(lambda t:.9+1.30*t,0,2.42,.33)): put(step(),x,V-9,pan=(-1)**i*.12)   # A: out of the gate
put(wind(7.9),0,V-20,a=.6,r=.15,dst=bed)
put(fence(.4),2.47,V-10); put(fence(.8),2.72,V-9); put(land(),3.878,V-7,r=.2)   # G: over the wire, down into the yard
for i,x in enumerate(walk(lambda t:1.64+trap(t,4.40,5.55,1.0,0,.55),4.66,5.5,.33)): put(step(),x,V-9,pan=(-1)**i*.12)   # I
for x in walk(lambda t:1.0+1.22*(t-6.2),6.2,7.9,.30): put(heel(),x,V-13,pan=.25)   # W: his wife
put(cut(S["boom_mid"],0,2.2),6.2,V-10,r=1.2); put(beat(2),6.3,V-11,r=.3)
put(cut(S["room"],10,5.2),7.95,V-21,a=.3,r=.5,dst=bed)
for a,b in((8.15,8.42),(8.72,8.99),(9.29,9.56),(9.86,10.13),(10.36,10.72)): put(pitch(cut(S["scratch"],turn("n",(.04,.22,.65)),.42),g.uniform(.95,1.1)),a,V-14,a=.01,r=.10)   # J: a nail on the wall
put(wind(4.4,20),13.2,V-23,a=.6,r=.4,dst=bed)
for a,d in((16.0,.06),(16.24,.26),(16.62,.08),(16.95,.10)): put(filt(cut(S["fluor"],91.0+.1*turn("b",(0,1,2,3)),d),110,None),a,V-13,a=.002,r=.02)   # the lamp gives out
put(cut(S["door"],.30,1.4),17.0,V-11,r=.6); put(filt(cut(S["siren"],4.9,3.6),250,2600),17.3,V-11,a=.7,r=1.0)
put(cut(S["knife"],.06,.95),20.85,V-14,r=.4); put(cut(S["boom_mid"],0,2.4),21.05,V-11,r=1.3)
put(cut(S["room"],40,5),23.0,V-19,a=.8,r=.8,dst=bed); put(cut(S["door"],.30,2.4),27.34,V-6,r=1.2)
put(wind(4.4,30),27.8,V-19,a=.3,r=.3,dst=bed)
for i,x in enumerate((28.12,28.38,28.88,29.23)): put(step(),x,V-8,pan=(-1)**i*.1)   # the feet of the recorded run in climb.py
for i,x in enumerate((29.55,29.83,30.08,30.35,30.61,30.88,31.13)): put(fence(.42),x,V-(8 if i==0 else 11)-.4*(i%2),r=.15)   # each hand as it takes the wire
put(cut(S["fence_shake"],4.55,1.3),31.40,V-11,r=.6); put(land(),32.2,V-9,r=.2)
put(cut(S["room"],60,21.6),32.3,V-22,a=.5,r=.3,dst=bed); put(filt(cut(S["fluor"],100,21.6),90,None),32.3,V-31,a=.5,r=.3,dst=bed)
for x in lands(lambda t:trap(t,31.4,34.0,3.22,0,.6),32.2,34.05,3.22,.33): put(step(),x,V-15,pan=-.2)
for x in lands(lambda t:trap(t,31.9,34.25,2.431,0,.5),32.2,34.2,2.431,.30): put(heel(),x,V-13,pan=.2)
put(tap(),35.08,V-14); put(cut(S["kiss"],.10,.42),38.33,V-10,r=.22); put(beat(3),37.3,V-11,a=.5,r=.6); put(tap(),39.6,V-13)
for x in [42.42,42.7]+lands(lambda t:trap(t,42.72,44.45,1.496,.3,.35),42.73,44.5,1.496,.25)+[44.88]: put(step(),x,V-11)
put(cut(S["type"],.03,2.25),47.9,V-11,r=.1)
put(cut(S["boom_mid"],0,2.2),50.35,V-13,a=.4,r=1.2); put(cut(S["boom_big"],0,1.35),52.55,V-5,r=.35); put(beat(2,.66),52.6,V-9,a=.1,r=.02); put(cut(S["boom_mid"],0,.75),53.88,V-6,r=.5)
v0=rd("au/v.mp3")*1.0; v=np.zeros((N,2)); a,b=int(38.16*SR),int(49.3*SR)
for s,off in((v0[:a],0),(v0[a:b],.9),(v0[b:],1.4)): i=int(round((len(v0[:a]) if off==.9 else len(v0[:b]) if off==1.4 else 0)+off*SR)); s=s[:N-i].copy(); s[:200]*=np.linspace(0,1,200)[:,None]; s[-200:]*=np.linspace(1,0,200)[:,None]; v[i:i+len(s)]+=s
v=filt(v,70,None); v*=10**(-17/20)/rms(v[np.abs(v).mean(1)>.01])
m=filt(S['music_doc'][:N].copy(),35,12000); m*=10**(-31/20)/rms(m); m*=np.interp(np.arange(N)/SR,[0,6.1,6.3,7.8,8.1,12.8,13.1,17.2,17.6,23,27.5,28,31.9,32.4,37,38.3,39.2,50,50.9,51.0,52.4,52.7,53.85,53.9],[1.1,1.1,1.6,1.6,1.1,1.2,.8,.9,1.5,1,1.1,1.6,1.7,1,1.1,.5,1,1.3,1.5,.35,.35,1.6,1.8,0])[:,None]
e=np.abs(v).mean(1); env=np.convolve(e,np.ones(6000)/6000,"same"); duck=1-.40*np.clip(env/.05,0,1); y=v+(m+1.8*bed)*duck[:,None]+fx*(1-.45*(1-duck)[:,None]/.4); y[int(54.6*SR):]*=0
enc=lambda af,out:subprocess.run(f"ffmpeg -y -hide_banner -f f32le -ac 2 -ar {SR} -i - -af {af} -ar 48000 {out}",shell=True,input=y.astype("f4").tobytes(),capture_output=True).stderr.decode()
I=float(__import__("re").findall(r"I:\s+(-?[\d.]+) LUFS",enc("ebur128","-f null -"))[-1]); enc(f"volume={-14.5-I}dB,alimiter=limit=0.8:attack=3:release=80:level=0","au/mix.wav")   # one fixed gain: quiet moments are never pumped up
db=lambda x:round(20*np.log10(rms(x)),1); print("voice",db(v),"effects",db(fx),"room",db(bed),"music",db(m),"gain",round(-14.5-I,1))
if len(__import__("sys").argv)>1: np.savez("au/stems.npz",v=v.astype("f4"),fx=fx.astype("f4"),bed=bed.astype("f4"),m=m.astype("f4"))
