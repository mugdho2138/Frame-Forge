import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
import numpy as np,cv2,math,cairocffi as cr
from PIL import Image,ImageFilter
from stickman.lettering import outlined
W,H=1080,1920
b=np.asarray(Image.open("/tmp/bg.png")).astype("f4")/255; b=cv2.resize(b[150:150+1742,50:50+980],(W,H),interpolation=cv2.INTER_CUBIC)
y,x=np.mgrid[0:H,0:W].astype("f4"); d=np.hypot((x-540)/760,(y-800)/900); b=b*(1.04-.50*np.clip(d-.55,0,1)[...,None]); top=np.clip(1-y/560,0,1)[...,None]; b*=1-.62*top**.6; b=np.clip(b,0,1); b=b*.8+.2*b*b*(3-2*b)
im=Image.fromarray((np.clip(b,0,1)*255).astype("u1")).convert("RGBA")
def put(a,cx,cy,w,rot=0,sh=16):
    a=np.clip(a,0,1); al=np.maximum(a[...,3:],1e-4); q=Image.fromarray((np.dstack([a[...,:3]/al,a[...,3:]]).clip(0,1)*255).astype("u1"),"RGBA"); q=q.crop(q.getbbox()); q=q.resize((w,round(q.height*w/q.width)),Image.LANCZOS).rotate(rot,Image.BICUBIC,expand=True)
    p=(round(cx-q.width/2),round(cy-q.height/2)); s=Image.new("RGBA",im.size); s.paste((0,0,0,170),(p[0]+4,p[1]+sh),q.split()[3]); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(q,(max(0,p[0]),max(0,p[1]))); return q.size
print(put(outlined("৬০০০ গাছ!",300,"ffffff",width=40),540,190,960,2)); print(put(outlined("কিন্তু কেন?!",240,"ffdf1f",width=36),540,450,780,2))
# the man, big, looking up at it
a=np.asarray(Image.open("/tmp/andy.png")).astype("f4")/255; y0,y1,x0,x1=427,1568,485,1150; a=a[y0-4:y0+860,x0-10:x1+10]
q=Image.fromarray((np.dstack([a[...,:3]/np.maximum(a[...,3:],1e-4),a[...,3:]]).clip(0,1)*255).astype("u1"),"RGBA"); w=670; q=q.resize((w,round(q.height*w/q.width)),Image.LANCZOS)
p=(-24,H-q.height+150); s=Image.new("RGBA",im.size); s.paste((0,0,0,150),(p[0]+16,p[1]+10),q.split()[3]); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(22))); l=Image.new("RGBA",im.size); l.paste(q,p,q); im.alpha_composite(l)
# arrow to the chair
S=cr.ImageSurface(cr.FORMAT_ARGB32,W,H); k=cr.Context(S); k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_join(cr.LINE_JOIN_ROUND)
P0,P1,P2,E=(925,1560),(1010,1330),(880,1130),(690,1075)
def draw(c,wd,g):
    k.set_source_rgb(*c); k.set_line_width(wd); k.move_to(*P0); k.curve_to(*P1,*P2,E[0]+60,E[1]+16); k.stroke()
    t=math.atan2(E[1]+16-P2[1],E[0]+60-P2[0]); f=lambda r,u:(E[0]+60+r*math.cos(t+u),E[1]+16+r*math.sin(t+u)); k.move_to(*f(95,0)); k.line_to(*f(80,2.0)); k.line_to(*f(80,-2.0)); k.close_path(); k.set_line_width(g); k.stroke_preserve(); k.fill()
draw((.07,.05,.05),66,46); draw((.93,.10,.09),38,10)
v=np.ndarray((H,W,4),"u1",S.get_data())[:,:,[2,1,0,3]].copy(); im.alpha_composite(Image.fromarray(v,"RGBA"))
im.convert("RGB").save("thumbnail.jpg",quality=93); im.convert("RGB").resize((180,320),Image.LANCZOS).save("/tmp/small.png")
