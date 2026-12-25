"""Voices into lines and lips: python lips.py  -> voices/NN.wav, voices/lips.json
Every line is cut at its own time; the text is laid along the sound (Viterbi), so ম ব প close the lips where they are heard."""
import numpy as np, subprocess, json, wave
from pathlib import Path
V=Path(__file__).resolve().parents[1]/"voices"; SR=44100; FPS=30
T=[("G","সজীব... বাড়ি চল, বাপ।",3.04),("S","তুমি আমার বাবা না।",1.76),("G","বাপরে চিনলি না, সজীব?",2.24),("N","সেই রাতে আমার বাবার গলা ভোর পর্যন্ত আমাকে ডেকেছে। আমি যাইনি।",5.04),("B","ও সজীব! ভাত জুড়ায়া যায়। এইদিকে আয়, বাপ। এইদিকে।",4.64),("N","হাজার গলার ভিড়েও ওই একটা গলা আমি চিনতাম। মা মারা যাওয়ার পর ওই বাড়িতে ছিলাম শুধু আমরা দুজন।",7.6),("B","খাস না ক্যান, বাপ? শরীর খারাপ?",2.24),("S","আব্বা, একটা কথা কইতাম।",2.24),("B","আগে খা। কথা তো আর পলাইয়া যাইতেছে না।",3.52),("B","ব্যাগ গুছাইছস ক্যান, বাপ?",1.92),("S","ঢাকায় একটা কাজ পাইছি, আব্বা। আজকেই যাইতেছি।",3.04),("B","আজকেই? আমারে একবার কইলিও না?",2.48),("S","কইলে আপনি যাইতে দিতেন না।",1.92),("B","ঢাকা অনেক বড় শহর, বাপ। ওইখানে পথ হারাইলে তোরে ডাকব কে?",3.92),("S","আমি আর ছোট নাই, আব্বা! আপনার ডাক আমার আর লাগব না!",3.6),("N","ভেবেছিলাম, বাবা একবার ডাকবেন। ডাকলেই আমি ফিরে যেতাম। বাবা ডাকেননি।",7.04),("N","আব্বা, কেমন আছেন? এর পরে কী লিখব, ছয় মাসেও খুঁজে পাইনি। একটা চিঠিও পাঠানো হয়নি।",7.52),("G","সজীব... বাড়ি আয়, বাপ।",2.64),("N","চাদরটা বাবার জন্য। আমি যে ফিরছি, সেটা তাঁকে জানাইনি। ভেবেছিলাম, চমকে দেব।",6.24)]
def ff(args,x=None): return np.frombuffer(subprocess.run(["ffmpeg","-v","error",*args,"-ac","1","-ar",str(SR),"-f","f32le","-"],input=None if x is None else x.astype("<f4").tobytes(),capture_output=True,check=True).stdout,"<f4").copy()
def filt(x,af): return ff(["-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",af],x)
def save(p,x): f=wave.open(str(p),"wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes()); f.close()
CL={**dict.fromkeys("মবপভফ","m"),**dict.fromkeys("শসষচছজঝযতদ","t")}; VO={"া":"a","ি":"e","ী":"e","ে":"e","ৈ":"o","ো":"o","ৌ":"o","ু":"o","ূ":"o","আ":"a","ই":"e","ঈ":"e","এ":"e","ও":"o","উ":"o","ঊ":"o","অ":"o"}
def units(s):
    o=["_"]; q=list(s.replace("ড়","ড়").replace("য়","য়").replace("ঢ়","ঢ়"))
    for i,c in enumerate(q):
        n=q[i+1] if i+1<len(q) else " "
        if c in ".,!?। ": 
            if o[-1]!="_": o.append("_" if c!=" " else "-")
        elif c in VO: o.append(VO[c])
        elif "ক"<=c<="হ" or c in"ড়ঢ়য়":
            o.append(CL.get(c,"c")); 
            if n in"" or (("ক"<=n<="হ") and n not in"্"): o.append("o")
    return [u for k,u in enumerate(o) if not (u=="-" and k+1<len(o) and o[k+1]=="_")]+([] if o[-1]=="_" else ["_"])
def track(x,s):
    h=SR//FPS; n=len(x)//h+1; x=np.pad(x,(1024,2048)); F=np.stack([np.abs(np.fft.rfft(x[i*h+h//2:i*h+h//2+2048]*np.hanning(2048))) for i in range(n)]); fr=np.fft.rfftfreq(2048,1/SR); b=lambda a,c:np.sqrt((F[:,(fr>=a)&(fr<c)]**2).sum(1))+1e-6
    e=np.log10(b(80,5000)); hi,lo=np.percentile(e,95),np.percentile(e,95)-2.2; E=np.clip((e-lo)/(hi-lo),0,1); back=np.log10(b(250,950)/b(1300,3000)); hiss=np.log10(b(4000,9000)/b(150,3500)); first=np.log10(b(600,1100)/b(200,500)); z=lambda v:(v-np.median(v[E>.4]))/(v[E>.4].std()+1e-6); back,hiss,first=z(back),z(hiss),z(first)
    c={"_":2.2*E*E*3,"-":.45+.4*E,"m":1.1*np.abs(E-.42)*2+.25*hiss.clip(0),"t":.9-.5*hiss,"c":.75+.5*np.abs(E-.6),"a":1.6*(1-E)*2-.35*first+.35,"o":1.5*(1-E)*2-.35*back+.4,"e":1.5*(1-E)*2+.35*back+.4}
    U=units(s); lim={"_":999,"-":3,"m":4,"t":5,"c":4}; m=len(U); D=np.full((n+1,m+1),1e9); D[0,0]=0; B={}; C=[np.concatenate([[0],np.cumsum(c[u])]) for u in U]
    for j in range(1,m+1):
        u=U[j-1]; lo_=0 if u in"_-" else 2 if u=="m" else 1; hi_=lim.get(u,9)
        for i in range(n+1):
            for d in range(lo_,min(hi_,i)+1):
                v=D[i-d,j-1]+C[j-1][i]-C[j-1][i-d]+(.12*(d-3)**2 if u in"aoe" and d<3 else 0)+(.02*(d-5)**2 if u in"aoe" and d>5 else 0)
                if v<D[i,j]: D[i,j]=v; B[i,j]=d
    i=n; o=[]
    for j in range(m,0,-1): d=B[i,j]; o=[(U[j-1],i-d+k) for k in range(d)]+o; i-=d
    sh=[u for u,_ in o]; op=np.clip(E*1.15-.05,.15,1); op=np.convolve(np.pad(op,1,mode="edge"),[.25,.5,.25],"valid"); R=[]
    for k,u in enumerate(sh):
        if u in "_-": g="_" if E[k]<.3 else "e"
        else: g={"m":"m","t":"teeth","c":"e"}.get(u,u)
        R.append([g,round(float(op[k])*(.55 if u in"ct-" else 1),2)])
    for k in range(1,n-1):  # nothing lives for one frame only
        if R[k][0]!=R[k-1][0] and R[k][0]!=R[k+1][0] and R[k][0]!="m": R[k][0]=R[k-1][0]
    return R,round(float(D[n,m])/n,2)
if __name__=="__main__":
    x=ff(["-i",str(V/"all.mp3")]); s=0; O=[]
    for i,(w,t,d) in enumerate(T):
        y=x[int(s*SR):int((s+d)*SR)]; s+=d; e=np.sqrt(np.convolve(y**2,np.ones(882)/882,"same")); on=np.where(e>.010)[0]; y=y[max(0,on[0]-1300):on[-1]+2600]; k=min(900,len(y)//8); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k)
        if w=="S": y=filt(y,"rubberband=pitch=1.10:formant=shifted")
        if w in"BG": y=filt(y,"rubberband=pitch=0.94:formant=shifted")
        a=np.sqrt(np.convolve(y**2,np.ones(2205)/2205,"same")); r=np.sqrt((y[a>.25*a.max()]**2).mean()); y=y*({"N":.115,"S":.115,"B":.115,"G":.10}[w]*(.72 if i==1 else 1.12 if i in(4,14) else 1))/r; y=np.tanh(y*1.1)/1.1
        L,c=track(y,t); save(V/f"{i:02d}.wav",y); O.append(dict(who=w,text=t,dur=round(len(y)/SR,3),lips=L)); print(i,w,round(len(y)/SR,2),c,"".join({"_":"_","teeth":"t"}.get(q,q) for q,_ in L))
    json.dump(O,open(V/"lips.json","w"),ensure_ascii=False)
