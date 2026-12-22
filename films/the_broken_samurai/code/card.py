from PIL import Image, ImageDraw, ImageFont, ImageFilter
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'; F=lambda z: ImageFont.truetype(SER,z,index=0)
def track(d,xy,t,f,fill,sp):
    x,y=xy
    for ch in t: d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)+sp
    return x-sp
def width(t,f,sp): d=ImageDraw.Draw(Image.new('L',(4,4))); return sum(d.textlength(c,font=f)+sp for c in t)-sp
def card(im,name,role,kan,side):
    """Lower corner: red seal, name, thin line, role."""
    W,H=im.size; k=H/1080; fn,fr,fs=F(int(58*k)),F(int(27*k)),F(int((38 if len(kan)==1 else 31)*k)); wn,wr=width(name,fn,9*k),width(role,fr,1.5*k); w=max(wn,wr); sw=int(56*k); sh=int((56 if len(kan)==1 else 84)*k); full=sw+24*k+w
    x=int(84*k) if side=='l' else int(W-84*k-full); y=int(H-84*k-112*k); lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    g=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(g).rectangle(((x-30*k)/8,(y+4*k)/8,(x+full+30*k)/8,(y+118*k)/8),fill=205); g=g.filter(ImageFilter.GaussianBlur(H/8*.055)).resize((W,H)); im=Image.composite(Image.new('RGB',im.size,(6,7,10)),im,g)
    d.rectangle((x,y+10*k,x+sw,y+10*k+sh),fill=(176,34,28,255)); d.rectangle((x+4*k,y+14*k,x+sw-4*k,y+6*k+sh),outline=(245,236,220,230),width=max(1,int(2*k)))
    for i,c in enumerate(kan): d.text((x+sw/2,y+10*k+sh/2+(i-(len(kan)-1)/2)*33*k),c,font=fs,fill=(250,243,230,255),anchor='mm')
    tx=x+sw+24*k; track(d,(tx,y-16*k),name,fn,(255,252,245,255),9*k); d.rectangle((tx,y+66*k,tx+w,y+66*k+max(1,2*k)),fill=(200,50,40,255)); track(d,(tx,y+74*k),role,fr,(232,228,218,255),1.5*k)
    im=im.convert('RGBA'); im.alpha_composite(lay); return im.convert('RGB')
def title(im):
    W,H=im.size; k=H/1080; a,b='THE SAMURAI OF','BROKEN THINGS'; fa,fb=F(int(46*k)),F(int(112*k)); wa,wb=width(a,fa,16*k),width(b,fb,10*k); y=int(150*k)
    g=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(g).rectangle(((W-wb)/16,y/8,(W+wb)/16,(y+230*k)/8),fill=165); g=g.filter(ImageFilter.GaussianBlur(H/8*.09)).resize((W,H)); im=Image.composite(Image.new('RGB',im.size,(8,6,6)),im,g).convert('RGBA'); lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    track(d,((W-wa)/2,y),a,fa,(240,232,218,255),16*k); track(d,((W-wb)/2,y+62*k),b,fb,(255,252,245,255),10*k)
    x0,x1=(W-wb)/2,(W+wb)/2; yy=y+232*k; pts=[(x0,yy),(x0+wb*.46,yy),(x0+wb*.485,yy-13*k),(x0+wb*.505,yy+15*k),(x0+wb*.53,yy),(x1,yy)]; d.line(pts,fill=(226,170,66,255),width=max(2,int(4*k)),joint='curve')
    im.alpha_composite(lay); return im.convert('RGB')
