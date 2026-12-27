"""The hero, more detailed: curly brown hair made of locks, shaded face, orange hoodie with strings and pocket."""
from ugg import *; import crew
SH.update(hero=(.300,.300,0))
def locks(p,L,P):
    k=p.k; rx,ry,_=SH["hero"]; T=P.turn; r=np.random.default_rng(21); w=getattr(P,"wind",0)
    def lock(x,y,s,a,tone):
        k.save(); k.translate(x,y); k.rotate(a); k.scale(s,s)
        k.move_to(-.085,0); k.curve_to(-.12,.10,-.05,.20,.045,.205); k.curve_to(.10,.205,.125,.165,.095,.145); k.curve_to(.11,.09,.115,.05,.085,0); k.curve_to(.04,-.03,-.04,-.03,-.085,0); k.close_path()
        p.soft(L.hair,-.08,0,.06,.2,.72*tone,1.50*tone); k.fill_preserve(); p.ink(.020)
        for q in(-.035,.012,.052): k.move_to(q,.01); k.curve_to(q-.022,.08,q+.004,.14,q+.036,.172); p.ink(.0075,"ffd3a0" if q>0 else INK,.38 if q>0 else .55)
        k.restore()
    # back volume
    k.move_to(-rx*1.05,-ry*.30); k.curve_to(-rx*1.38,ry*.45,-rx*.95,ry*1.36,0,ry*1.38); k.curve_to(rx*.95,ry*1.36,rx*1.38,ry*.45,rx*1.05,-ry*.30); k.curve_to(rx*.95,ry*.1,rx*.90,ry*.35,rx*.80,ry*.48); k.curve_to(rx*.3,ry*.62,-rx*.3,ry*.62,-rx*.80,ry*.48); k.curve_to(-rx*.90,ry*.35,-rx*.95,ry*.1,-rx*1.05,-ry*.30); k.close_path(); p.soft(L.hair,-rx,ry*1.3,rx,0,.70,1.1); k.fill_preserve(); p.ink(.030)
    for i,t in enumerate(np.linspace(pi+.05,-.05,11)): lock(rx*1.00*cos(t),ry*.36+ry*.72*sin(t),1.02+.14*r.random(),(t-pi/2)*.92+r.uniform(-.2,.2)+w*.5,.95+.1*r.random())
    for i,t in enumerate(np.linspace(pi-.35,.35,7)): lock(rx*.66*cos(t)+T*.02,ry*.50+ry*.50*sin(t),1.0+.12*r.random(),(t-pi/2)*.75+r.uniform(-.25,.25)+w*.4,1.05+.1*r.random())
    for x,a,s_ in((-.80,2.3,.80),(-.46,2.75,.88),(-.10,3.25,.80),(.28,2.80,.92),(.62,3.45,.86),(.86,3.75,.72)): lock(x*rx+T*.035,ry*.66,s_,a+w*.3,1.0)
    k.save(); k.translate(T*.02-.180,-.085); k.rotate(-.35); k.rectangle(-.058,-.022,.116,.044); k.set_source_rgb(*RGB("f7e3bd")); k.fill_preserve(); p.ink(.012); k.rectangle(-.018,-.022,.036,.044); k.set_source_rgb(*RGB("e2b878")); k.fill(); k.restore()
stick.EXTRAS["locks"]=("head",locks)
def hoodie2(p,L,P):
    k=p.k; f=.196*L.belly; h=.56; x=P.turn*f*.35; C="f07a24"
    def body(): p.curve([(-f*1.10,.02),(-f*1.13,h*.42),(-f*.98,h*.82),(-f*.45,h*1.0),(f*.45,h*1.0),(f*.98,h*.82),(f*1.13,h*.42),(f*1.10,.02),(f*.7,-.055),(0,-.068),(-f*.7,-.055)],True)
    body(); p.soft(C,-f,0,f*.7,h,.68,1.12); k.fill(); k.save(); body(); k.clip()
    for a,b,c,d_ in((-.17,.42,-.12,.30),(.16,.40,.12,.27),(-.18,.16,-.10,.10),(.19,.20,.13,.13)): k.move_to(a,b); k.curve_to(a*.85,b-.04,c,d_+.03,c,d_); p.ink(.012,"a8480e",.75); k.move_to(a+.010,b); k.curve_to(a*.85+.010,b-.04,c+.010,d_+.03,c+.010,d_); p.ink(.009,"ffb36a",.7)
    k.rectangle(-f*1.4,-.075,f*2.8,.062); k.set_source_rgb(*RGB("c9570f")); k.fill(); [ (k.move_to(q,-.07),k.line_to(q,-.018),p.ink(.007,"8a3608",.8)) for q in np.arange(-.22,.23,.030)]; k.move_to(-f*1.3,-.012); k.line_to(f*1.3,-.012); p.ink(.012)
    k.restore(); body(); p.ink(.034)
    k.move_to(x-.120,.030); k.line_to(x-.120,.090); k.curve_to(x-.105,.135,x-.085,.165,x-.070,.185); k.line_to(x+.070,.185); k.curve_to(x+.085,.165,x+.105,.135,x+.120,.090); k.line_to(x+.120,.030); k.close_path(); p.soft(C,-.1,.02,.1,.2,.80,1.0); k.fill_preserve(); p.ink(.017)
    k.move_to(-f*1.02,h*.86); k.curve_to(-f*.95,h*1.10,f*.95,h*1.10,f*1.02,h*.86); k.curve_to(f*.6,h*.66,x+.05,h*.60,x,h*.60); k.curve_to(x-.05,h*.60,-f*.6,h*.66,-f*1.02,h*.86); k.close_path(); p.soft(C,-f,h*.6,f*.5,h,.76,1.14); k.fill_preserve(); p.ink(.026)
    for q in(-1,1): k.move_to(x+q*.045,h*.70); k.curve_to(x+q*.055,h*.58,x+q*.045,h*.52,x+q*.052,h*.44); p.ink(.026); k.move_to(x+q*.045,h*.70); k.curve_to(x+q*.055,h*.58,x+q*.045,h*.52,x+q*.052,h*.44); p.ink(.013,"fff4e2")
stick.EXTRAS["hoodie2"]=("body",hoodie2)
B=dict(skin="fbe3cf",style="none",hair="6a3a22",wear="genji",top="f07a24",trim="f07a24",shoes="3a2a3a",belly=1.02)
add("hero",**B,extra=("hoodie2","locks")); add("hero_car",**B,extra=("hoodie2","belt","locks")); SH["hero_car"]=SH["hero"]
def spin(d,a): return lambda k:(k.save(),k.translate(0,-.95),k.rotate(a),k.translate(0,.95),d(k),k.restore())
