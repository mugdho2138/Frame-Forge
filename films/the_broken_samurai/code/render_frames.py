from onetake import *; from card3 import intro,name_title,CARDS; import os
os.makedirs('out/frames',exist_ok=True)
for i,x in enumerate(sys.argv[1:]):
    n,t=x.split(':'); t=float(t); c0=time.time(); im=shot(film_at(t),1920,1080); im.save(f'out/frames/{n}_clean.png'); im=intro(im,*CARDS[t]) if t in CARDS else name_title(im) if t>71 else im; im.save(f'out/frames/{n}.png'); print(n,t,round(time.time()-c0,1),flush=True)
