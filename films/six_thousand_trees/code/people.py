"""The people of the valley. Drawn for this film."""
import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from math import pi,sin,cos
import numpy as np
from functools import lru_cache
from stickman import stick,extras
from stickman.stick import extra,hold,INK,_rgb as RGB,_shade,Pose as P
SK="f6cfa8"
@extra("flatcap")
def flatcap(p,L,Q):
    k=p.k; s=1 if Q.turn>=0 else -1
    def top():
        k.move_to(-.315*s,.120); k.curve_to(-.375*s,.255,-.245*s,.385,-.02*s,.385); k.curve_to(.17*s,.385,.325*s,.300,.352*s,.150); k.curve_to(.18*s,.178,-.14*s,.178,-.315*s,.120); k.close_path()
    top(); p.soft("7a6a52",-.3,.12,.2,.40,.72,1.45); k.fill()
    k.save(); top(); k.clip()
    for i in range(-7,8): k.move_to(i*.055,.08); k.line_to(i*.055+.05,.42); p.ink(.008,"4f4334",.55); k.move_to(-.4,.10+.045*(i+7)*.8); k.line_to(.4,.13+.045*(i+7)*.8); p.ink(.008,"b8a47c",.45)
    k.restore(); top(); p.ink(.034)
    k.move_to(.03*s,.150); k.curve_to(.18*s,.180,.33*s,.170,.425*s,.105); k.curve_to(.30*s,.090,.13*s,.090,.03*s,.150); k.close_path(); p.soft("5f5240",0,.09,0,.18,.8,1.3); k.fill_preserve(); p.ink(.024)
    p.oval(0,.388,.026,.016); k.set_source_rgb(*RGB("5f5240")); k.fill_preserve(); p.ink(.014)
@extra("waistcoat",on="body")
def waistcoat(p,L,Q):
    k=p.k; m=Q.turn*.05
    for s in(-1,1):
        def side(): k.move_to(m+s*.030,.02); k.curve_to(m+s*.030,.18,m+s*.050,.26,m+s*.115,.515); k.line_to(s*.150,.500); k.curve_to(s*.185,.36,s*.200,.20,s*.192,.05); k.curve_to(s*.12,.005,m+s*.07,-.005,m+s*.030,.02); k.close_path()
        side(); p.soft("4c6b52" if L.name!="winston70" else "8a4a3a",-.2,0,.2,.5,.78,1.25); k.fill(); k.save(); side(); k.clip()
        for i in range(-6,7): k.move_to(i*.04,-.1); k.line_to(i*.04,.6); p.ink(.005,"ffffff",.16)
        k.restore(); side(); p.ink(.020)
        k.move_to(s*.085,.15); k.line_to(s*.150,.16); p.ink(.012)
    for y in(.06,.13,.20): p.oval(m,y,.012,.012); k.set_source_rgb(*RGB("e2b23c")); k.fill_preserve(); p.ink(.008)
    k.move_to(m+.03,.135); k.curve_to(m+.06,.09,m+.09,.10,m+.115,.150); p.ink(.010,"e2b23c")
@extra("dress",on="body")
def dress(p,L,Q):
    """A flared summer dress with small daffodils, and an open cardigan."""
    k=p.k; w=.02*sin(Q.x*30)
    def skirt(): k.move_to(-.135,.115); k.curve_to(-.175,-.02,-.265,-.20,-.300+w,-.375); k.curve_to(-.20,-.425,-.10,-.385,0,-.405); k.curve_to(.10,-.425,.20,-.385,.300+w,-.375); k.curve_to(.265,-.20,.175,-.02,.135,.115); k.close_path()
    skirt(); p.soft(L.top,-.25,-.4,.2,.1,.80,1.08); k.fill(); k.save(); skirt(); k.clip()
    for i,(x,y) in enumerate(((-.17,-.12),(-.05,-.05),(.09,-.10),(.19,-.20),(-.02,-.21),(-.13,-.28),(.08,-.32),(-.24,-.33),(.22,-.35),(.02,.06))):
        for j in range(6): a=j*pi/3+i; p.oval(x+.019*cos(a),y+.019*sin(a),.012,.012); k.set_source_rgb(*RGB("ffd83a")); k.fill()
        p.oval(x,y,.010,.010); k.set_source_rgb(*RGB("f08a1a")); k.fill()
    for x in(-.12,.0,.13): k.move_to(x*.7,.08); k.curve_to(x,-.1,x*1.4,-.25,x*1.7,-.42); p.ink(.008,INK,.22)
    k.restore(); skirt(); p.ink(.026)
    k.move_to(-.140,.108); k.line_to(.140,.108); p.ink(.040); k.move_to(-.136,.108); k.line_to(.136,.108); p.ink(.020,"f7b718")
    for s in(-1,1):
        def c(): k.move_to(s*.050,.500); k.curve_to(s*.085,.36,s*.095,.20,s*.105,.035); k.line_to(s*.190,.045); k.curve_to(s*.180,.22,s*.180,.36,s*.160,.485); k.close_path()
        c(); p.soft(L.trim,-.2,0,.2,.5,.82,1.12); k.fill_preserve(); p.ink(.018)
    k.move_to(-.055,.505); k.curve_to(-.03,.44,.03,.44,.055,.505); k.set_source_rgb(*RGB(L.skin)); k.fill_preserve(); p.ink(.014)
@extra("strawhat")
def strawhat(p,L,Q):
    k=p.k; t=Q.turn*.04
    def brim(): k.move_to(-.475+t,.150); k.curve_to(-.40+t,.275,.40+t,.275,.475+t,.150); k.curve_to(.36+t,.095,-.36+t,.095,-.475+t,.150); k.close_path()
    def crown_(): k.move_to(-.235+t,.205); k.curve_to(-.235+t,.40,-.15+t,.450,t,.450); k.curve_to(.15+t,.450,.235+t,.40,.235+t,.205); k.curve_to(.1+t,.235,-.1+t,.235,-.235+t,.205); k.close_path()
    brim(); p.soft("eccb78",-.3,.1,.2,.27,.80,1.06); k.fill_preserve(); p.ink(.030)
    crown_(); p.soft("f0d488",-.2,.2,.1,.45,.82,1.05); k.fill(); k.save(); crown_(); k.clip()
    for i in range(6): k.move_to(-.3+t,.25+.036*i); k.curve_to(-.1+t,.275+.036*i,.1+t,.275+.036*i,.3+t,.25+.036*i); p.ink(.007,"a8803a",.6)
    k.move_to(-.26+t,.232); k.curve_to(-.1+t,.262,.1+t,.262,.26+t,.232); p.ink(.062,"f7b718"); k.restore(); crown_(); p.ink(.028)
    x,y=.155+t,.262
    for j in range(6): a=j*pi/3+.3; p.oval(x+.040*cos(a),y+.040*sin(a),.031,.020,a); k.set_source_rgb(*RGB("ffe14a")); k.fill_preserve(); p.ink(.010)
    p.oval(x,y,.024,.024); k.set_source_rgb(*RGB("f58a14")); k.fill_preserve(); p.ink(.010)
@extra("aviator")
def aviator(p,L,Q):
    k=p.k; t=Q.turn*.06
    def cap(): k.move_to(-.325,-.13); k.curve_to(-.38,.10,-.34,.38,0,.385); k.curve_to(.34,.38,.38,.10,.325,-.13); k.curve_to(.27,-.16,.25,-.10,.245,-.02); k.curve_to(.25,.10,.20,.165,0+t,.170); k.curve_to(-.20,.165,-.25,.10,-.245,-.02); k.curve_to(-.25,-.10,-.27,-.16,-.325,-.13); k.close_path()
    cap(); p.soft("8a5a34",-.3,-.1,.2,.38,.72,1.45); k.fill_preserve(); p.ink(.032)
    k.move_to(t,.172); k.line_to(0,.383); p.ink(.010,INK,.6)
    k.move_to(-.33,.21); k.curve_to(-.15,.27,.15,.27,.33,.21); p.ink(.050); k.move_to(-.33,.21); k.curve_to(-.15,.27,.15,.27,.33,.21); p.ink(.026,"3a2a20")
    for s in(-1,1): p.oval(t+s*.098,.262,.090,.066); p.soft("8fd4ea",-.1,.2,.1,.33,.75,1.25); k.fill_preserve(); p.ink(.036); p.oval(t+s*.098,.262,.090,.066); p.ink(.014,"d8b25a"); k.move_to(t+s*.098-.04,.275); k.line_to(t+s*.098-.005,.30); p.ink(.014,"ffffff",.9)
@extra("beanie")
def beanie(p,L,Q):
    k=p.k
    def c(): k.move_to(-.305,.115); k.curve_to(-.32,.33,-.20,.415,0,.415); k.curve_to(.20,.415,.32,.33,.305,.115); k.close_path()
    c(); p.soft("d8472f",-.2,.1,.2,.4,.78,1.25); k.fill_preserve(); p.ink(.032); k.move_to(-.315,.135); k.curve_to(-.1,.185,.1,.185,.315,.135); p.ink(.110); k.move_to(-.310,.135); k.curve_to(-.1,.185,.1,.185,.310,.135); p.ink(.074,"f0e2c4")
    for i in range(-5,6): k.move_to(i*.052,.125); k.line_to(i*.052,.195); p.ink(.009,"a8936a",.8)
    p.oval(0,.440,.062,.058); p.soft("f0e2c4",-.05,.4,.05,.5,.85,1.05); k.fill_preserve(); p.ink(.022)
@extra("dungarees",on="body")
def dungarees(p,L,Q):
    k=p.k; m=Q.turn*.04; c="3f6fa0" if L.name=="tom" else "c9772f"
    def b(): k.move_to(-.195,.19); k.line_to(m-.110,.20); k.line_to(m-.100,.37); k.line_to(m+.100,.37); k.line_to(m+.110,.20); k.line_to(.195,.19); k.curve_to(.205,.08,.17,-.02,.12,-.03); k.line_to(-.12,-.03); k.curve_to(-.17,-.02,-.205,.08,-.195,.19); k.close_path()
    b(); p.soft(c,-.2,-.03,.2,.37,.8,1.2); k.fill_preserve(); p.ink(.022)
    for s in(-1,1): k.move_to(m+s*.085,.355); k.line_to(s*.120,.53); p.ink(.046); k.move_to(m+s*.085,.355); k.line_to(s*.120,.53); p.ink(.024,c); p.oval(m+s*.082,.345,.015,.015); k.set_source_rgb(*RGB("e2b23c")); k.fill_preserve(); p.ink(.008)
    k.rectangle(m-.06,.215,.12,.085); p.ink(.012)
@extra("redscarf",on="body")
def redscarf(p,L,Q):
    k=p.k; c="e8482f"
    for w,q in((.110,INK),(.078,c)): k.move_to(-.115,.520); k.curve_to(-.05,.470,.05,.470,.115,.520); p.ink(w,q)
    for w,q in((.100,INK),(.068,c)): k.move_to(.10,.50); k.curve_to(.22,.49,.27,.56,.40,.53); p.ink(w,q)
    for x in(.20,.28,.355): k.move_to(x,.495); k.line_to(x+.008,.56); p.ink(.014,"fff1d6")
@hold("spade")
def spade(p,x,y,Q):
    k=p.k; k.translate(x,y); k.rotate(.10); k.move_to(0,.36); k.line_to(0,-.52); p.ink(.050); k.move_to(0,.36); k.line_to(0,-.52); p.ink(.026,"c08a4a"); k.move_to(-.06,.37); k.line_to(.06,.37); p.ink(.050); k.move_to(-.055,.37); k.line_to(.055,.37); p.ink(.024,"c08a4a")
    k.move_to(-.085,-.48); k.line_to(.085,-.48); k.line_to(.080,-.66); k.curve_to(.05,-.75,-.05,-.75,-.080,-.66); k.close_path(); p.soft("b9c2ca",-.1,-.7,.1,-.5,.75,1.15); k.fill_preserve(); p.ink(.022)
@hold("sapling")
def sapling(p,x,y,Q):
    k=p.k; k.translate(x,y); k.move_to(0,-.10); k.curve_to(.01,.12,-.01,.25,.02,.44); p.ink(.036); k.move_to(0,-.10); k.curve_to(.01,.12,-.01,.25,.02,.44); p.ink(.014,"8a6a48")
    for i,(a,b,r) in enumerate(((.02,.46,.3),(-.075,.36,2.6),(.095,.33,.5),(-.085,.24,2.9),(.085,.20,.2),(-.03,.43,2.0),(.07,.42,.9))): p.oval(a,b,.058,.031,r); p.soft("7fbf45",a-.05,b-.03,a+.05,b+.03,.8,1.25); k.fill_preserve(); p.ink(.014)
    p.oval(0,-.14,.088,.075); p.soft("7a5236",-.08,-.2,.08,-.08,.75,1.2); k.fill_preserve(); p.ink(.022)
@hold("cane")
def cane(p,x,y,Q):
    k=p.k
    for w,c in((.050,INK),(.026,"8a5a30")): k.move_to(x+.015,y-.575); k.line_to(x,y+.01); k.curve_to(x-.005,y+.075,x-.10,y+.075,x-.095,y+.005); p.ink(w,c)
@hold("camera")
def camera(p,x,y,Q):
    k=p.k; k.rectangle(x-.105,y-.055,.21,.135); p.soft("2c3038",x-.1,y-.05,x+.1,y+.08,.8,1.8); k.fill_preserve(); p.ink(.022); k.rectangle(x-.04,y+.08,.08,.035); k.set_source_rgb(*RGB("3a3f48")); k.fill_preserve(); p.ink(.014)
    p.oval(x,y+.010,.052,.052); k.set_source_rgb(*RGB("9aa3ad")); k.fill_preserve(); p.ink(.016); p.oval(x,y+.010,.032,.032); p.soft("3a86c8",x-.03,y-.02,x+.03,y+.04,.7,1.6); k.fill_preserve(); p.ink(.010)
@hold("tea")
def tea(p,x,y,Q):
    k=p.k; k.rectangle(x-.045,y-.03,.09,.095); k.set_source_rgb(*RGB("f4efe4")); k.fill_preserve(); p.ink(.018); k.move_to(x-.045,y+.018); k.line_to(x+.045,y+.018); p.ink(.020,"4a90c0")
    for i in(-1,1): k.move_to(x+i*.016,y+.09); k.curve_to(x+i*.036,y+.12,x-i*.006,y+.15,x+i*.018,y+.185); p.ink(.010,"ffffff",.8)
CAST=dict(
 winston=dict(skin=SK,hair="6b5a4a",style="short",wear="shirt",top="e9e2d0",low="none",scarf="",beard="moustache",beard_color="6b5a4a",belly=1.10,shoes="6b4a30",extra=["flatcap","waistcoat"]),
 winston70=dict(size=.95,skin="ffe3cd",hair="eeece6",style="short",wear="shirt",top="dfe6ea",low="none",scarf="",beard="chin",beard_color="fbfaf6",glasses="round",belly=1.14,shoes="6b4a30",extra=["waistcoat","flatcap"]),
 janet=dict(size=.93,skin="fbdcc4",hair="b5653a",streak="e0a070",style="long",wear="tee",top="5f9fc0",trim="fff1d0",low="none",scarf="",lashes=True,lips="d8505a",belly=.88,shoes="c8432f",extra=["dress","strawhat"]),
 andy=dict(size=1.02,skin="f0c49a",hair="3a2a20",style="none",wear="hoodie",top="9a6236",trim="f0d9a0",low="none",scarf="",beard="stubble",belly=1.0,shoes="3a2a20",extra=["redscarf","aviator"]),
 tom=dict(size=1.06,skin="d9a273",hair="2a1f1a",style="none",wear="shirt",top="e8b53a",low="none",scarf="",beard="stubble",belly=.98,shoes="3a5a3a",extra=["dungarees","beanie"]),
 meg=dict(size=.92,skin="fcdcc8",hair="d9702c",streak="f2a060",style="braid",wear="tee",top="6fae8a",trim="fff1d0",low="none",scarf="",lashes=True,lips="d8505a",belly=.92,shoes="3a5a3a",extra=["dungarees"]),
)
for n,r in CAST.items(): stick.CAST[n]=stick.look(n,dict(r))
@lru_cache(32)
def dog(pose="sit",turn=1,px=520,old=False,wag=0.0):
    """Biscuit, the farm collie. A picture 1.2 m wide and 1.0 m high, feet at the bottom + .06."""
    p=stick.Pen(px,1.2,1.0,.06); k=p.k; k.scale(turn,1); B="2b2a30"; Wt="fbf6ea"
    def leg(x,y0,x1): k.move_to(x,y0); k.line_to(x1,.035); p.ink(.058); k.move_to(x1-.004,.022); k.line_to(x1+.052,.022); p.ink(.048)
    if pose=="sit":
        k.move_to(-.17,.10); k.curve_to(-.36,.06,-.42,.14+.05*wag,-.44,.26+.08*wag); p.ink(.094); k.move_to(-.17,.10); k.curve_to(-.36,.06,-.42,.14+.05*wag,-.44,.24+.08*wag); p.ink(.050,B)
        p.curve([(-.20,.06),(-.23,.22),(-.10,.42),(.06,.50),(.16,.40),(.14,.20),(.10,.05)],True); p.soft(B,-.2,0,.1,.5,.8,1.9); k.fill_preserve(); p.ink(.030)
        p.curve([(.03,.44),(.14,.42),(.155,.24),(.12,.10),(.05,.20)],True); k.set_source_rgb(*RGB(Wt)); k.fill_preserve(); p.ink(.014); leg(.10,.20,.11); leg(.03,.16,.02); hx,hy=.115,.60
    else:
        k.move_to(-.27,.38); k.curve_to(-.40,.42,-.46,.52+.05*wag,-.44,.64+.05*wag); p.ink(.094); k.move_to(-.27,.38); k.curve_to(-.40,.42,-.46,.52+.05*wag,-.44,.62+.05*wag); p.ink(.050,B)
        for a,b in((-.22,-.25),(-.15,-.12),(.12,.09),(.19,.22)): leg(a,.30,b)
        p.curve([(-.29,.36),(-.20,.46),(.04,.45),(.20,.47),(.25,.35),(.14,.25),(-.10,.27),(-.25,.26)],True); p.soft(B,-.2,.2,.1,.5,.8,1.9); k.fill_preserve(); p.ink(.030)
        p.curve([(.12,.44),(.23,.44),(.245,.32),(.14,.26),(.08,.34)],True); k.set_source_rgb(*RGB(Wt)); k.fill(); hx,hy=.255,.585
    k.save(); k.translate(hx,hy)
    for s in(-1,1): k.move_to(s*.045,.095); k.curve_to(s*.07,.20,s*.13,.215,s*.150,.17); k.curve_to(s*.155,.12,s*.135,.08,s*.115,.045); k.close_path(); p.soft(B,-.1,0,.1,.2,.8,1.8); k.fill_preserve(); p.ink(.026)
    p.oval(0,.0,.150,.135); p.soft(B,-.1,-.1,.1,.12,.8,1.9); k.fill(); k.save(); p.oval(0,0,.150,.135); k.clip(); k.move_to(-.018,.15); k.curve_to(-.02,.04,-.10,-.0,-.10,-.15); k.line_to(.13,-.15); k.curve_to(.12,0,.04,.04,.030,.15); k.close_path(); k.set_source_rgb(*RGB(Wt)); k.fill(); k.restore(); p.oval(0,0,.150,.135); p.ink(.028)
    for s in(-1,1): p.oval(.012+s*.062,.020,.027,.031); k.set_source_rgb(1,1,1); k.fill_preserve(); p.ink(.010); p.oval(.022+s*.062,.020,.016,.019); k.set_source_rgb(*RGB("1a1412")); k.fill(); p.oval(.028+s*.062,.028,.005,.005); k.set_source_rgb(1,1,1); k.fill()
    p.oval(.026,-.040,.027,.020); k.set_source_rgb(*RGB("1a1412")); k.fill(); k.move_to(.026,-.058); k.line_to(.026,-.075); k.move_to(-.025,-.070); k.curve_to(-.01,-.100,.02,-.095,.026,-.075); k.curve_to(.035,-.095,.065,-.100,.078,-.070); p.ink(.012)
    if not old: k.move_to(.008,-.088); k.curve_to(.008,-.135,.048,-.135,.048,-.088); k.close_path(); k.set_source_rgb(*RGB("e86a72")); k.fill_preserve(); p.ink(.010)
    k.restore(); k.move_to(hx-.115,hy-.125); k.curve_to(hx-.04,hy-.165,hx+.05,hy-.165,hx+.11,hy-.115); p.ink(.046); k.move_to(hx-.11,hy-.125); k.curve_to(hx-.04,hy-.163,hx+.05,hy-.163,hx+.105,hy-.115); p.ink(.024,"d8472f"); p.oval(hx+.0,hy-.175,.020,.020); k.set_source_rgb(*RGB("f2c230")); k.fill_preserve(); p.ink(.010)
    return p.image()
