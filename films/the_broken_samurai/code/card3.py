from card import *; import numpy as np
from scipy.ndimage import gaussian_filter as gf
def ink(w,h,seed,ang=0.):
    """Dry brush stroke: solid start, streaks at the end, rough edges."""
    r=np.random.default_rng(seed); y,x=np.mgrid[0:h,0:w]; u=x/w; v=(y/h-.5)*2; edge=gf(r.random((h,w)),(1.2,14)); edge=(edge-edge.min())/np.ptp(edge); st=gf(r.random((h,1)),(1.,0)); st=(st-st.min())/np.ptp(st); body=1-np.abs(v+.10*np.sin(u*5+seed))**2.2-.55*(1-np.minimum(1,u*14))-.35*edge; dry=np.clip((u-.50)/.5,0,1); a=np.clip(body*6,0,1)*np.where(st+.22*edge>dry*1.02,1,.0+.25*(1-dry)); a*=np.clip((1-u)*9,0,1)
    return Image.fromarray((gf(a,.7)*255).astype('u1'))
def intro(im,name,label,line,kan,side='l',y0=None,z=1.):
    W,H=im.size; k=H/1080*z; fk=F(int(150*k)); fn=F(int(92*k)); fl=F(int(28*k)); fr=F(int(27*k)); wn=width(name,fn,14*k); wl=width(label,fl,7*k); wr=width(line,fr,1.5*k); kw=int(150*k*len(kan)*.62+30*k) if len(kan)>1 else int(165*k); w=kw+30*k+max(wn,wl,wr); x=(28*k if name=='THE BOY' else 80*k) if side=='l' else W-80*k-w; y=(H-292*k) if y0 is None else y0*k/z
    g=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(g).rectangle(((x-50*k)/8,(y+20*k)/8,(x+w+50*k)/8,(y+215*k)/8),fill=225); g=g.filter(ImageFilter.GaussianBlur(H/8*.07)).resize((W,H)); im=Image.composite(Image.new('RGB',im.size,(5,6,9)),im,g).convert('RGBA'); lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    s=ink(int((w-kw)*1.02+60*k),int(74*k),len(name)); lay.paste(Image.new('RGBA',s.size,(150,22,18,235)),(int(x+kw-6*k),int(y+72*k)),s)
    fz=int((150 if len(kan)==1 else 104)*k); f2=F(fz)
    for i,c in enumerate(kan): d.text((x+kw/2-10*k,y+118*k+(i-(len(kan)-1)/2)*100*k),c,font=f2,fill=(196,34,28,255),anchor='mm')
    tx=x+kw+22*k; track(d,(tx+3*k,y+6*k),label,fl,(226,178,84,255),7*k); track(d,(tx,y+34*k),name,fn,(255,252,245,255),14*k); track(d,(tx+3*k,y+166*k),line,fr,(236,231,220,255),1.5*k); im.alpha_composite(lay); return im.convert('RGB')
def name_title(im,a='THE BROKEN',b='SAMURAI'):
    W,H=im.size; k=H/1080; fa,fb=F(int(58*k)),F(int(176*k)); wa,wb=width(a,fa,26*k),width(b,fb,20*k); y=70*k; g=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(g).rectangle(((W-wb)/16,y/8,(W+wb)/16,(y+330*k)/8),fill=190); g=g.filter(ImageFilter.GaussianBlur(H/8*.10)).resize((W,H)); im=Image.composite(Image.new('RGB',im.size,(8,5,5)),im,g).convert('RGBA'); lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    s=ink(int(wb*1.12),int(120*k),4); lay.paste(Image.new('RGBA',s.size,(150,22,18,225)),(int((W-wb*1.08)/2),int(y+165*k)),s); track(d,((W-wa)/2,y),a,fa,(240,232,218,255),26*k); track(d,((W-wb)/2,y+58*k),b,fb,(255,252,245,255),20*k)
    x0,yy=(W-wb)/2+wb*.052,y+188*k; pts=[(x0+wb*.40,yy-70*k),(x0+wb*.425,yy-22*k),(x0+wb*.405,yy+8*k),(x0+wb*.44,yy+52*k),(x0+wb*.43,yy+100*k)]; d.line(pts,fill=(236,178,70,255),width=max(2,int(7*k)),joint='curve'); d.line([pts[2],(x0+wb*.372,yy+34*k)],fill=(236,178,70,255),width=max(2,int(5*k))); d.line([pts[1],(x0+wb*.455,yy-2*k)],fill=(236,178,70,255),width=max(2,int(5*k)))
    im.alpha_composite(lay); return im.convert('RGB')
CARDS={7.5:('TETSU','THE MAIN CHARACTER','They threw him away. He is still counting.','鉄','r',896,.74),31.0:('KUROGANE','LORD OF THE BLACK ARMY','He breaks everything he touches.','黒鉄','l',896,.74),40.0:('MANY YEARS AGO','A MOUNTAIN IN WINTER','Before Kurogane had an army.','昔','l',56,.80),48.2:('THE BOY','AT THE CLOSED GATE','Nobody remembers his name.','童','l',70),56.4:('GENZO','THE SAMURAI MASTER','His gate never opens for broken things.','源','r',50)}
