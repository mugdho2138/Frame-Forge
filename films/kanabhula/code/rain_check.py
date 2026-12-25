"""Which recording is rain and which is a wheel: python rain_check.py a.wav b.wav ...
Rain is an even hiss: energy wide between 500 and 10000 Hz, no hum below, no beat that comes again and again."""
import sys, numpy as np, subprocess
SR=44100
for p in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,"<f4").astype(float)
    n=4096; F=np.stack([np.abs(np.fft.rfft(x[i:i+n]*np.hanning(n)))**2 for i in range(0,len(x)-n,n//2)]); f=np.fft.rfftfreq(n,1/SR); S=F.mean(0); b=lambda a,c:100*S[(f>=a)&(f<c)].sum()/S[f>30].sum(); mid=S[(f>400)&(f<9000)]
    h=int(.01*SR); e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); e=e/e.mean()-1; A=np.abs(np.fft.rfft(e*np.hanning(len(e)))); g=np.fft.rfftfreq(len(e),.01); k=(g>.7)&(g<25); beat=A[k].max()/np.median(A[k])
    print(p.split("/")[-1],"| <200Hz %.0f%%, 200-800 %.0f%%, 800-3000 %.0f%%, 3000-10000 %.0f%% | even %.2f | beat %.1f at %.1f Hz | swing %.2f"%(b(30,200),b(200,800),b(800,3000),b(3000,10000),np.exp(np.log(mid+1e-12).mean())/mid.mean(),beat,g[k][A[k].argmax()],e.std()))
