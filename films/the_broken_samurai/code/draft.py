from onetake import *; import army, cv2, os; from cards_move import draw, title; from clockwork import *
k,n=int(sys.argv[1]),int(sys.argv[2]); a,b=(float(x) for x in sys.argv[3:5]) if len(sys.argv)>4 else (0,LEN); FPS=int(os.environ.get('FPS',10)); D='out/fast'; os.makedirs(D,exist_ok=True); W,H=480,270
F=list(range(int(a*FPS),int(b*FPS))); F=F[k::n] if len(sys.argv)<=5 else F; t0=time.time()
for i in F:
    o=i/FPS; t=story(o); x=glide((t-66.1)/1.9) if t>66.1 else 0; im=np.asarray(shot(film_at(t,x>=1,o),W,H,1)).astype(np.float32)
    if 0<x<1: im=im*(1-x)+np.asarray(shot(film_at(t,True,o),W,H,1)).astype(np.float32)*x
    im*=glide(o/1.)*(1-glide((t+.45)/.35)*(1-glide((t-.1)/.6)))*(1-glide((t-34.95)/.33)*(1-glide((t-35.65)/.6))); draw(im,t); title(im,t); im*=1-glide((o-LEN+.7)/.65); cv2.imwrite(f'{D}/{i:05d}.jpg',cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[1,92])
print(k,len(F),'frames',round(time.time()-t0,1),'s')
