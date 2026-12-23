import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
import scenes as X
from building import write
from stickman.render import ClipRenderer
from PIL import Image, ImageDraw

def label(O,t,x,y,w,h,c,plain=False):
    from stickman.lettering import letters
    m=letters(t,h,plain); q=min(1,w/m.width); m=m.resize((int(m.width*q),int(m.height*q)))
    O.paste(tuple(int(c[k:k+2],16) for k in(0,2,4)),(int(x+(w-m.width)/2),int(y+(h*1.3-m.height)/2)),m)
W,H=540,960;G=16;T=74;kit=X.load();R=ClipRenderer(W,H,scale=1.5)
for part in (0,8):
    O=Image.new('RGB',(4*W+5*G,90+2*(H+T+G)),(243,233,212)); d=ImageDraw.Draw(O)
    write(O,f"চোরের খাতায় ৫টা নাম · দৃশ্য {'১-৮' if part==0 else '৯-১৬'}",(G,14,1300,64),"8c1f1c")
    for j in range(8):
        i=part+j; x=G+(j%4)*(W+G); y=90+(j//4)*(H+T+G)
        im=Image.frombytes('RGB',(W,H),X.picture(R,kit,i,W,H)); im.save(f'scene{i+1:02d}.jpg',quality=93); O.paste(im,(x,y))
        label(O,"".join("০১২৩৪৫৬৭৮৯"[int(c)] for c in str(i+1))+". "+X.S[i][1],x,y+H+10,W,42,"2a2024")
    O.save(f'scenes{1+part//8}.jpg',quality=92)
