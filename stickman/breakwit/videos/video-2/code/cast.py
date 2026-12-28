"""The cast of 'He Broke Back Into Prison', drawn on Sable's own skeleton in his own line. Sable himself is untouched."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); SABLE=os.environ.get("SABLE") or os.path.abspath(HERE+"/../../../../../../sable"); sys.path.insert(0,SABLE)   # a checkout of the branch breakwit-sable
import numpy as np, cv2, re
from math import sin,cos,radians,atan2,degrees
from stickman.sable import sable, art, face
from stickman.sable.sable import INK,PAPER,UNITS,LINE,limb,solid,stroke,hand,_yaw,part
from stickman.sable.bones import Pose,solve
from stickman.sable.poses import POSES
art.UN=UNITS
U=lambda v:v/max(np.linalg.norm(v),1e-6)
f2=lambda v:f"{v[0]:.1f} {v[1]:.1f}"
SKIN="#ebe3d6"
C=dict(
 wife=dict(sw=25,ww=15,hw=22,top="#1f5a5c",low="#26242c",shoe="#1d1a20",th=.82,H=.955,r=38),
 wife0=dict(sw=24,ww=14,hw=20,top="#b04a68",low="#ebe3d6",shoe="#f0ece4",th=.80,H=.955,r=38),   # his wife fourteen years ago
 inmate=dict(sw=33,ww=27,hw=27,top="#7f97ad",low="#7389a0",shoe="#cfc8ba",th=1.12,H=1.0,r=40),
 guard=dict(sw=37,ww=35,hw=33,top="#2f3f5e",low="#20283a",shoe="#17161b",th=1.2,H=1.03,r=41),
 cop=dict(sw=33,ww=28,hw=28,top="#5b7391",low="#262c38",shoe="#17161b",th=1.08,H=1.0,r=39),
 girl=dict(sw=17,ww=15,hw=20,top="#d9b23c",low=SKIN,shoe="#8c2f3c",th=.72,H=.64,r=44))
def lashes(k): return "".join(stroke(f"M{x} {y}l{dx} {dy}",3.6) for x,y,dx,dy in((10,-7,8,-5),(12,-3,9,-1)))
def lips(kind,y=23):
    red="#b3202c"
    if kind=="kiss": return part(f"M-6 {y}Q-4 {y-6} 0 {y-3}Q4 {y-6} 6 {y}Q4 {y+7} 0 {y+7}Q-4 {y+7} -6 {y}Z",red,2.6)
    if kind=="talk": return part(f"M-10 {y-1}Q-4 {y-6} 0 {y-3}Q4 {y-6} 10 {y-1}Q5 {y+9} 0 {y+9}Q-5 {y+9} -10 {y-1}Z",red,2.6)
    if kind=="flat": return part(f"M-9 {y}Q-4 {y-4.5} 0 {y-2.6}Q4 {y-4.5} 9 {y}Q4 {y+5} 0 {y+5}Q-4 {y+5} -9 {y}Z",red,1.8)+stroke(f"M-9 {y}Q0 {y+1.5} 9 {y}",2)
    return part(f"M-10 {y+.5}Q-4 {y-3.6} 0 {y-1.8}Q5 {y-4.4} 13 {y-5}Q8 {y+5} 0 {y+5}Q-6 {y+4.6} -10 {y+.5}Z",red,1.8)+stroke(f"M-10 {y+.5}Q2 {y+3} 15 {y-6}",2.4)
def figure(who,P,extra="",J=None):
    cop=who=="cop"; young=who=="wife0"; c=C[who]; who="guard" if cop else "wife" if young else who; J=solve(P)[0] if J is None else J; R=_yaw(J,P.view); k=UNITS*c["H"]; p=lambda n:np.array((R[n][0],-R[n][1]))*k
    hips,mid,neck,head=(p(n) for n in("hips","mid","neck","head")); th=c["th"]; r=c["r"]
    if who=="girl": head=neck+U(head-neck)*50
    nar=.74+.26*abs(cos(radians(P.view))); sw,ww,hw=c["sw"]*nar,c["ww"]*nar,c["hw"]*nar; sd=1 if P.view>=0 else -1
    up=U(neck-mid); ac=np.array((-up[1],up[0])); ac=ac if ac[0]>0 else -ac
    zc=(R["neck"][2]+R["hips"][2])/2; coat=who=="wife"; dress=who=="girl"; top=c["top"]
    def arm(s):
        a,e,w=p(s+"sh"),p(s+"el"),p(s+"wr"); a=a+U(hips-neck)*3+U(neck-a)*(4 if who!="guard" else -2); q=1 if s=="r" else -1
        t=11.5*th; d=R[s+"hand"]; d=np.array((d[0],-d[1])); d=d if np.linalg.norm(d)>.15 else w-e
        cut=e+(w-e)*.90; W=[(0,t*1.12),(.45,t*.98),(.55,t),(1,t*.86)]
        ln,co=solid(limb([a,e,cut],W,True,.1),top); kind=getattr(P,s+"h"); hi,hc=hand(kind,w,d,(q*(-1 if getattr(P,s+"w")[1]>1.3 else 1)),.92*(.9 if who in("wife","girl") else 1.04)*(.75 if who=="girl" else 1))
        wr=solid(limb([e+(w-e)*.8,w+U(w-e)*3],[(0,6*th),(1,5.4*th)],True,.2),SKIN); n=np.array((-U(w-e)[1],U(w-e)[0])); cu=cut
        cuff=stroke(f"M{f2(cu-n*t*.92-U(w-e)*9)}Q{f2(cu-U(w-e)*5)} {f2(cu+n*t*.92-U(w-e)*9)}",3.4)
        fold="".join(stroke(f"M{f2(e+U(a-e)*j-n*t*.8)}q{U(w-a)[0]*5+3:.1f} {4:.1f} {n[0]*t*.9:.1f} {n[1]*t*.9:.1f}",2.4) for j in(5,-7)) if who!="girl" else ""
        if who=="inmate":   # white long sleeve under the short uniform sleeve
            sl=a+(e-a)*.78; m=solid(limb([a,sl],[(0,t*1.2),(1,t*1.3)],True,.05),top); ln,co=solid(limb([a,e,cut],W,True,.1),"#dcd6ca"); ln+=m[0]; co+=m[1]
            N=np.array((-U(e-a)[1],U(e-a)[0])); fold+=stroke(f"M{f2(sl-N*t*1.25)}Q{f2(sl+U(e-a)*3)} {f2(sl+N*t*1.25)}",4.4)
        if who=="guard":
            m_=a+(e-a)*.42; fold+=part(f"M{f2(m_+np.array((-8,-10)))}h16v11q-1 8 -8 11q-7 -3 -8 -11Z","#c9a24a",3)
        fr=solid(limb([e+(cut-e)*.12,cut],[(0,t*.98),(1,t*.86)],True,.1),top if who!="inmate" else "#dcd6ca")
        again=fr[0]+f'<path d="{limb([e-(cut-e)*.1,cut],[(0,t*.98-3),(1,t*.86-1)],True,.1)}" fill="{top if who!="inmate" else "#dcd6ca"}"/>'
        cl=top if who!="inmate" else "#dcd6ca"; sa=a+(e-a)*.30; whole=solid(limb([sa,e,cut],[(0,t*1.08),(.45,t*.98),(.55,t),(1,t*.86)],True,.1),cl)   # the arm in front of the body, drawn round with its line; only the shoulder grows out of the coat
        again=whole[0]+whole[1]+f'<path d="{limb([a+(e-a)*.10,sa+(e-a)*.16],[(0,t*1.08-3),(1,t*1.06-2.6)],True,.1)}" fill="{top}"/>'
        if who=="inmate": again+=m[1]+fold.split("/>")[-2].join(("",""))*0
        z=(R[s+"wr"][2]+R[s+"el"][2])/2
        return dict(z=z,ln=wr[0]+hi+ln,co=wr[1]+hc+co+cuff+fold,again=wr[0]+hi+wr[1]+hc+again+cuff)
    def leg(s):
        a,kn,f=p(s+"hip"),p(s+"knee"),p(s+"ankle"); t=13*th; bare=who=="girl"
        W=[(0,t*1.25),(.5,t*(.92 if coat else 1.06)),(1,t*(.62 if coat else 1.1))]
        if bare: W=[(0,8),(1,6)]
        ln,co=solid(limb([a,kn,f+np.array((0,-2))],W,True,.1),SKIN if bare else c["low"]); q=1 if s=="r" else -1
        dx=sd*(10+17*abs(sin(radians(P.view)))) if abs(P.view)>12 else q*7
        if coat: sh=f"M{f2(f+(-9,-34))}L{f2(f+(9,-34))}L{f2(f+(10,-6))}Q{f2(f+(dx*1.6+6*sd,2))} {f2(f+(dx*1.5+4*sd,11))}L{f2(f+(-sd*4,11))}L{f2(f+(-sd*7,12))}L{f2(f+(-sd*11,12))}Z"
        else: sh=limb([f+np.array((-dx*.3,3)),f+np.array((dx,5))],[(0,9*th),(1,8*th)],True,1.1)
        s0,s1=solid(sh,c["shoe"]); return ln+s0,co+s1+("" if coat or bare else stroke(f"M{f2(kn+(-6,2))}q6 5 13 1",2.4)),(R[s+"ankle"][2]+R[s+"knee"][2])
    A={s:arm(s) for s in"lr"}; G={s:leg(s) for s in"lr"}
    sh=neck-up*17; n0,n1=neck-ac*10,neck+ac*10; a0,a1=sh-ac*sw,sh+ac*sw; m0,m1=mid-up*10-ac*ww,mid-up*10+ac*ww; h0,h1=hips-ac*hw,hips+ac*hw
    body=f"M{f2(n0+up*2)}Q{f2(a0+up*13)} {f2(a0)}C{f2(a0-up*34)} {f2(m0+up*26)} {f2(m0)}Q{f2(h0+up*22)} {f2(h0)}Q{f2(hips-up*8)} {f2(h1)}Q{f2(h1+up*22)} {f2(m1)}C{f2(m1+up*26)} {f2(a1-up*34)} {f2(a1)}Q{f2(a1+up*13)} {f2(n1+up*2)}Z"
    bl,bc=solid(body,top); det=""; skirt=""; cx=sin(radians(P.view))*sw*.75; fr=ac*cx   # fr: where his front middle sits
    N=lambda a,b:neck+ac*a+fr*np.clip(-b/60,0.1,1)+up*b
    if coat or dress:
        kl,kr=p("lknee"),p("rknee"); low=hips+((kl+kr)/2-hips)*(1.12 if coat else .95); dn=U(low-hips); sidev=np.array((-dn[1],dn[0])); sidev=sidev if sidev[0]>0 else -sidev
        if abs(dn[1])<.5: sidev=np.array((0,1.)) if False else sidev
        fl=abs(np.dot(kr-kl,sidev))/2+(17 if coat else 20); w0=mid-up*(11 if coat else 8); q0,q1=w0-ac*ww,w0+ac*ww; b0,b1=low-sidev*fl,low+sidev*fl
        sk=f"M{f2(q0)}C{f2(q0-up*30-ac*10)} {f2(b0-dn*50)} {f2(b0)}Q{f2(low+dn*13)} {f2(b1)}C{f2(b1-dn*50)} {f2(q1-up*30+ac*10)} {f2(q1)}Z"; s0,s1=solid(sk,top); skirt=s0+s1
        for u,v in((-.45,.55),(.5,.6),(.12,.98) ): skirt+=stroke(f"M{f2(w0+(low-w0)*(1-v)+ac*ww*u)}Q{f2(w0+(low-w0)*.7+sidev*fl*u*.8)} {f2(low+sidev*fl*u+dn*3)}",3)
    if young:   # a plain summer dress: round neck, white collar, thin belt
        det+=part(f"M{f2(N(-11,2))}Q{f2(N(-19,-12))} {f2(N(-2,-13))}L{f2(N(2,-13))}Q{f2(N(19,-12))} {f2(N(11,2))}Q{f2(N(0,-8))} {f2(N(-11,2))}Z","#f6f0e2",3); w0=mid-up*12; det+=stroke(f"M{f2(w0-ac*ww*1.0)}Q{f2(w0-up*6)} {f2(w0+ac*ww*1.0)}",5,"#f0e6d6")
    if coat and not young:
        for q in(-1,1): det+=part(f"M{f2(N(q*9,2))}L{f2(N(q*20,-16))}L{f2(N(q*14,-24))}L{f2(N(q*17,-30))}L{f2(N(q*1,-66))}L{f2(N(q*4,-22))}Z","#2c7071",3.6)
        det+=stroke(f"M{f2(N(1,-66))}L{f2(N(2,-98))}",3.4)
        for q in(-1,1):
            for b in(-78,-92): z=N(q*8,b); det+=f'<circle cx="{z[0]:.1f}" cy="{z[1]:.1f}" r="3" fill="#d8b767" stroke="{INK}" stroke-width="2"/>'
        w0=mid-up*13; det+=part(f"M{f2(w0-ac*ww*1.04+up*7)}Q{f2(w0+up*2)} {f2(w0+ac*ww*1.04+up*7)}L{f2(w0+ac*ww*1.06-up*6)}Q{f2(w0-up*11)} {f2(w0-ac*ww*1.06-up*6)}Z","#173f42",3.6)
        z=w0+fr*.9-up*1; det+=f'<rect x="{z[0]-7:.1f}" y="{z[1]-7:.1f}" width="14" height="14" rx="2" fill="#d8b767" stroke="{INK}" stroke-width="3"/>'
    if who=="inmate":
        det+=part(f"M{f2(N(-12,2))}L{f2(N(0,-34))}L{f2(N(12,2))}Z","#dcd6ca",3.8); z=N(15,-52)
        an=degrees(atan2(ac[1],ac[0])); det+=f'<g transform="translate({z[0]-13:.1f} {z[1]:.1f}) rotate({an:.1f})"><rect x="-5" y="-7" width="33" height="15" rx="1.5" fill="#f3efe4" stroke="{INK}" stroke-width="2.4"/><text x="11.5" y="5" font-family="DejaVu Sans Mono" font-weight="bold" font-size="10.5" text-anchor="middle" fill="{INK}">40817</text></g>'
        w0=hips+up*8; det+=stroke(f"M{f2(w0-ac*hw)}Q{f2(w0-up*5)} {f2(w0+ac*hw)}",4)+stroke(f"M{f2(N(-20,-80))}q8 8 18 5",2.4)+stroke(f"M{f2(N(18,-86))}q-6 9 -14 8",2.4)
    if who=="guard":
        for q in(-1,1): det+=part(f"M{f2(N(q*2,-3))}L{f2(N(q*13,4))}L{f2(N(q*17,-15))}Z","#3b4e73",3.2); det+=part(f"M{f2(N(q*10-7,-46))}L{f2(N(q*19-3*(q<0)*0,-46))}L{f2(N(q*19,-62))}L{f2(N(q*10-0,-66))}Z","#354769",2.4) if False else ""
        det+=part(f"M{f2(N(-4,-5))}L{f2(N(4,-5))}L{f2(N(5,-66))}L{f2(N(0,-76))}L{f2(N(-5,-66))}Z","#141824",3); z=N(19,-40)
        det+=part(f"M{f2(z+(0,-10))}l8 3v8q-1 7 -8 11q-7 -4 -8 -11v-8Z","#e0bb58",2.8)+f'<circle cx="{z[0]:.1f}" cy="{z[1]:.1f}" r="3" fill="#8a6a22"/>'
        z=N(-19,-40); det+=f'<rect x="{z[0]-10:.1f}" y="{z[1]-4:.1f}" width="20" height="8" fill="#e0bb58" stroke="{INK}" stroke-width="2.4"/>'
        w0=hips+up*12; det+=part(f"M{f2(w0-ac*hw*1.03+up*6)}Q{f2(w0-up*3)} {f2(w0+ac*hw*1.03+up*6)}L{f2(w0+ac*hw*1.03-up*8)}Q{f2(w0-up*17)} {f2(w0-ac*hw*1.03-up*8)}Z","#14131a",3)
        z=w0+fr*.7-up*6; det+=f'<rect x="{z[0]-8:.1f}" y="{z[1]-7:.1f}" width="16" height="13" rx="2" fill="#d9d4c8" stroke="{INK}" stroke-width="2.8"/>'
        z=w0+ac*hw*.72-up*8; det+=f'<rect x="{z[0]-8:.1f}" y="{z[1]-15:.1f}" width="16" height="27" rx="3" fill="#2b2b33" stroke="{INK}" stroke-width="3"/>'+stroke(f"M{z[0]+4:.1f} {z[1]-15:.1f}v-15",3.6)
        z=w0-ac*hw*.7-up*9; det+=stroke(f"M{f2(z)}m-6 6a6 6 0 1 0 12 0a6 6 0 1 0 -12 0",2.6,"#d8b767")+stroke(f"M{f2(z)}m-2 12l-4 15m6 -15l3 17",3.6,"#d8b767")
    if dress: det+=part(f"M{f2(N(-9,1))}Q{f2(N(-18,-12))} {f2(N(-2,-10))}L{f2(N(2,-10))}Q{f2(N(18,-12))} {f2(N(9,1))}Q{f2(N(0,-6))} {f2(N(-9,1))}Z","#f6f0e2",3)
    # head
    tn,nod,ti=J["face"]; look=np.clip(tn+P.view*.8,-55,55); fx=sin(radians(look))*r*.46; fy=sin(radians(nod))*r*.5; na=degrees(atan2((head-neck)[0],-(head-neck)[1])); rol=na*.7+ti*.4
    kk=1-abs(look)/260; bk=ft=hat=""; fc=f'<circle r="{r}" fill="{SKIN}" stroke="{INK}" stroke-width="{LINE}"/>'
    if who=="wife" and P.face=="calm": face.E["wcalm"]=face._e(face.D(11,10,0,-3,pupil=4.6)+face.arc(-10,-15,13,-19,3,4.4)); ey=face.eyes("wcalm",0,2)
    elif who=="wife" and P.face=="proud": face.E["wkiss"]=face._e(face.arc(-11,-1,11,-3,-5,5)+face.arc(-10,-15,13,-18,3,4.4)); ey=face.eyes("wkiss",0,2)
    else: ey=face.eyes(P.face,0,2)
    mo=face.mouth(P.mouth,0,2) if who!="wife" else ""
    if who=="wife":
        h="#1f1a22"; T=abs(fx)*.55; pf=float(np.clip((abs(look)-32)/18,0,1)); mir=-1 if look<0 else 1; g=lambda v:v*(1-.30*pf); b_=lambda v:v*(1-.42*pf)
        ey=re.sub(r'stroke-width="(6|7\.0|6\.5|7|7\.5)"','stroke-width="4.4"',ey); ey+=f'<g transform="translate(15.5 2)">{lashes(1)}</g><g transform="translate(-15.5 2) scale(-1 1)">{lashes(1)}</g>'; mo=lips(P.mouth or "smile")
        bk="".join(solid(f"M{-r*.98} {-r*.55}C{-r*1.62} {r*.2} {-r*1.12} {r*.9} {-r*1.42} {r*1.75}C{-r*1.15} {r*2.35} {-r*.35} {r*2.05} {-r*.2} {r*1.5}L{r*.2} {r*1.5}C{b_(r*.4)} {r*2.1} {b_(r*1.2)} {r*2.3} {b_(r*1.45)} {r*1.7}C{b_(r*1.1)} {r*.9} {b_(r*1.6)} {r*.2} {b_(r*.98)} {-r*.55}Z",h))
        ft=part(f"M{T-r*.18} {-r*.98}C{T-r*.55} {-r*.62} {-r*.85} {-r*.35} {-r*.90} {r*.42}C{-r*1.02} {r*.95} {-r*1.32} {r*.8} {-r*1.2} {-r*.1}C{-r*1.22} {-r*1.1} {-r*.35} {-r*1.42} {T-r*.18} {-r*1.22}C{r*.55} {-r*1.52} {g(r*1.28)} {-r*1.0} {g(r*1.2)} {-r*.5*pf}C{g(r*1.32)} {r*(.8-1.1*pf)} {g(r*1.02)} {r*(.95-1.2*pf)} {g(r*.93)} {r*(.35-.85*pf)}C{g(r*.86)} {-r*(.38+.3*pf)} {T+r*.45*(1-pf*.5)} {-r*(.5+.35*pf)} {T-r*.18} {-r*.98}Z",h,5)
        for d,w,cc in((f"M{T-r*.3} {-r*1.1}C{-r*.8} {-r*.9} {-r*1.05} {-r*.4} {-r*1.06} {r*.35}",3,"#5d5568"),*(() if pf>.3 else ((f"M{T+r*.05} {-r*1.12}C{r*.65} {-r*1.05} {r*1.0} {-r*.55} {r*1.05} {r*.2}",3,"#5d5568"),(f"M{T-r*.1} {-r*1.05}C{r*.4} {-r*.8} {r*.8} {-r*.6} {r*.98} {-r*.1}",2.4,"#463f50")))): ft+=stroke(d,w,cc)
        for q in((-1,) if pf>.3 else (-1,1)): ft+=f'<circle cx="{q*r*.93+abs(fx)*.2:.1f}" cy="{r*.52}" r="4" fill="#e8d9a8" stroke="{INK}" stroke-width="2"/>'
        bk+="".join(stroke(f"M{q*r*1.2} {r*.8}C{q*r*1.0} {r*1.3} {q*r*1.2} {r*1.6} {q*r*.95} {r*1.95}",2.8,"#4b4456") for q in((-1,) if pf>.3 else (-1,1)))
        ft=f'<g transform="scale({mir} 1)">{ft}</g>'; bk=f'<g transform="scale({mir} {.60 if young else 1})">{bk}</g>'
        if P.mouth=="kiss": mo=f'<g transform="translate({mir*23*pf:.1f} -3) scale({mir*(1-.18*pf):.2f} 1)">'+lips("kiss",22)+"</g>"
    if who=="inmate":
        h="#5b4636"; tufts=[(-.98,-.12),(-1.13,-.42),(-.92,-.5),(-1.0,-.86),(-.7,-.86),(-.62,-1.24),(-.36,-1.06),(-.12,-1.38),(.08,-1.1),(.42,-1.34),(.5,-1.02),(.86,-1.06),(.82,-.74),(1.12,-.62),(.98,-.36),(1.02,-.1),(.8,-.3),(.72,-.58),(.4,-.52),(.22,-.72),(-.02,-.5),(-.3,-.7),(-.5,-.48),(-.78,-.52),(-.8,-.24)]
        ft=part("M"+"L".join(f"{x*r+fx*.35*(y>-.9):.1f} {y*r:.1f}" for x,y in tufts)+"Z",h,5)
        mo=f'<path d="M{-r*.86-fx} {r*.12-fy}Q{-r*.62-fx*.3} {r*.36} {-r*.3} {r*.36}Q0 {r*.26} {r*.3} {r*.36}Q{r*.62-fx*.3} {r*.36} {r*.86-fx} {r*.12-fy}Q{r*.8-fx} {r*.96-fy} {-fx} {r*.96-fy}Q{-r*.8-fx} {r*.96-fy} {-r*.86-fx} {r*.12-fy}Z" fill="#c6bcae"/>'+mo
        mo+="".join(stroke(f"M{x} {y}v2.4",1.5,"#8a8074") for x,y in((-17,22),(-11,30),(-4,33),(4,33),(11,30),(17,22),(-14,17),(14,17),(-19,29),(19,29)))
        if not P.mouth: mo+=stroke("M-7 25q7 -3 14 0",3.4)
        mo+=stroke("M-24 13q6 4 13 2",2.2,"#8d8478")+stroke("M24 13q-6 4 -13 2",2.2,"#8d8478")
    if who=="guard":
        mo=(mo if P.mouth else (stroke("M-8 24q8 -3 16 0",3.4) if cop else ""))+("" if cop else part("M-20 23Q-10 10 0 16Q10 10 20 23Q10 24 0 20Q-10 24 -20 23Z","#6b625c",3))
        hat=part(f"M{-r*1.0} {-r*.42}C{-r*1.0} {-r*.75} {-r*1.38} {-r*.92} {-r*1.32} {-r*1.16}C{-r*.8} {-r*1.72} {r*.8} {-r*1.72} {r*1.32} {-r*1.16}C{r*1.38} {-r*.92} {r*1.0} {-r*.75} {r*1.0} {-r*.42}Z","#2b3956",6)
        hat+=part(f"M{-r*1.02} {-r*.72}Q0 {-r*.98} {r*1.02} {-r*.72}L{r*1.0} {-r*.42}Q0 {-r*.64} {-r*1.0} {-r*.42}Z","#14161f",4)
        hat+=part(f"M{-r*.92+fx*.6} {-r*.48}Q{fx} {-r*.72} {r*.92+fx*.6} {-r*.48}Q{fx*1.5} {-r*.1} {-r*.92+fx*.6} {-r*.48}Z","#0f1016",4)+stroke(f"M{fx-r*.5} {-r*.42}Q{fx} {-r*.36} {fx+r*.4} {-r*.44}",2.6,"#5b6378")
        hat+=part(f"M{fx} {-r*1.36}l9 5v9q-2 8 -9 12q-7 -4 -9 -12v-9Z","#e0bb58",3)
        ft="".join(part(f"M{q*r*.98} {-r*.45}q{q*3} {r*.3} {-q*1} {r*.5}l{-q*6} {-r*.1}v{-r*.35}Z","#a8622f" if cop else "#6b625c",3.4) for q in(-1,1))
    if who=="girl":
        h="#231d27"; mo=stroke("M-9 21Q0 30 9 21",4); ey=f'<circle cx="-15" cy="2" r="5.5" fill="{INK}"/><circle cx="15" cy="2" r="5.5" fill="{INK}"/><circle cx="-13" cy="0" r="1.8" fill="#fff"/><circle cx="17" cy="0" r="1.8" fill="#fff"/>'+stroke("M-22 -12q7 -4 13 0M9 -12q7 -4 13 0",3.4)+"".join(f'<ellipse cx="{x}" cy="14" rx="6" ry="4" fill="#e3a79a"/>' for x in(-24,24))
        for q in(-1,1): bk+="".join(solid(f"M{q*r*.8} {-r*.45}C{q*r*1.7} {-r*.8} {q*r*1.85} {r*.35} {q*r*1.38} {r*.95}C{q*r*1.3} {r*.4} {q*r*1.0} {r*.2} {q*r*.8} {-r*.45}Z",h)); ft+=part(f"M{q*r*.98} {-r*.42}m-7 -7l14 14m0 -14l-14 14","#b3202c",6)
        ft=part(f"M{-r} {-r*.02}C{-r*1.15} {-r*1.45} {r*1.15} {-r*1.45} {r} {-r*.02}C{r*.8} {-r*.45} {r*.5} {-r*.52} {r*.1} {-r*.5}C{-r*.4} {-r*.48} {-r*.8} {-r*.4} {-r} {-r*.02}Z",h,5)+ft
    G0=f'<g transform="translate({f2(head)}) rotate({rol:.1f})">'
    nk=solid(limb([neck-up*6,neck+(head-neck)*.7],[(0,8.5*th+1),(1,8*th+1)],True,.2),SKIN)
    far,near=sorted("lr",key=lambda s:G[s][2]); beh=[s for s in"lr" if A[s]["z"]<zc-.045]; fro=[s for s in"lr" if s not in beh]
    out=[G0+bk+"</g>"]+[A[s]["ln"]+A[s]["co"] for s in beh]+[G[far][0],G[far][1],G[near][0],G[near][1],("" if coat else skirt),nk[0],nk[1]]+[A[s]["ln"] for s in fro]+[bl,bc,(skirt if coat else "")]+[A[s]["co"] for s in fro]+[det]
    hd=G0+f'<defs><clipPath id="hc{who}"><circle r="{r+1}"/></clipPath></defs>'+fc+f'<g clip-path="url(#hc{who})"><g transform="translate({fx*(.86 if who!="sable" else 1):.1f} {fy+(5 if who=="guard" else 0):.1f}) scale({kk*(1-.10*abs(look)/55):.3f} 1)">{ey}{mo}</g></g><circle r="{r}" fill="none" stroke="{INK}" stroke-width="{LINE}"/>{ft}{hat}</g>'
    ov=[A[s]["again"] for s in fro if R[s+"wr"][2]>zc+.12]
    hi=[s for s in fro if R[s+"wr"][2]>zc+.12 and np.linalg.norm(p(s+"wr")-head)<r+40]
    out+=[A[s]["again"] for s in fro if R[s+"wr"][2]>zc+.12]+[hd]+[A[s]["again"] for s in hi]
    return "".join(out),dict(head=head,neck=neck,hips=hips,lwr=p("lwr"),rwr=p("rwr"),fx=fx)
def sable_svg(P,J=None):
    o_=sable._d; sable._d=art.smooth_d
    try: s=sable.svg(P,J)
    finally: sable._d=o_
    s=re.sub(r'stroke-width="([\d.]+)"',lambda g:f'stroke-width="{float(g[1])*.86:.2f}"',s[s.index(">")+1:-6])
    J=solve(P)[0] if J is None else J; R=_yaw(J,max(-75,min(75,P.view))); p=lambda n:np.array((R[n][0],-R[n][1]))*UNITS
    return s,{k:p(k) for k in("head","neck","hips","lwr","rwr")}
def shade(ch,k=1.0):
    """Every colour area of the drawing gets soft form; line and colour stay where they are."""
    rgb,a=ch[...,:3].copy(),ch[...,3]; H,W=a.shape; out=rgb.copy(); L=np.array((-.45,-.62,.64)); L=L/np.linalg.norm(L)
    solidm=(a>.9)&(rgb.max(-1)>.125); q=(rgb*255/9).astype(int); key=np.where(solidm,q[...,0]*1024+q[...,1]*32+q[...,2]+1,0)
    sk=((np.abs(rgb-np.array((235,227,214))/255).max(-1)<.03)|(np.abs(rgb-np.array((198,188,174))/255).max(-1)<.03))&solidm; key[sk]=999999
    v,n=np.unique(key[key>0],return_counts=True)
    for col in v[n>H*W*2e-4]:
        cn,lab,st,_=cv2.connectedComponentsWithStats((key==col).astype(np.uint8),connectivity=4)
        for c in range(1,cn):
            x,y,w,h,ar=st[c]
            if ar<H*W*1e-4: continue
            g=5; sl=np.s_[max(0,y-g):y+h+g,max(0,x-g):x+w+g]; m=(lab[sl]==c).astype(np.uint8); full=m.copy(); ct,hr=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
            for qq,hh in zip(ct,hr[0]):
                if hh[3]>=0 and cv2.contourArea(qq)<.10*w*h: cv2.drawContours(full,[qq],-1,1,-1)
            z=art.inflate(full,260).astype(np.float32); gx=cv2.Sobel(z,5,1,0,ksize=5)/128; gy=cv2.Sobel(z,5,0,1,ksize=5)/128
            nn=np.dstack((-gx,-gy,np.full_like(z,.85))); nn/=np.linalg.norm(nn,axis=2,keepdims=True); d=np.clip((nn@L)*.62+.40,0,1)[...,None]; d=d*d*(3-2*d)
            lit=np.array((.50,.53,.62))*(1-d)+np.array((1.05,1.04,1.02))*d; lit=1+(lit-1)*k; sp=np.clip(nn@L,0,1)[...,None]**24*.09*k
            mm=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)[...,None]*(m[...,None]>0); out[sl]=out[sl]*(1-mm)+(rgb[sl]*lit+sp)*mm
    return np.dstack((np.clip(out,0,1),a)).astype(np.float32)
def make(who,P,px=3.2,over="",box=None):
    """-> lit RGBA float, metres per pixel, pixel of the ground point (0,0), joints in pixels"""
    s,J=sable_svg(P) if who=="sable" else figure(who,P); x0,y0,w,h=box or(-260,-640,520,680)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*px:.0f}" height="{h*px:.0f}" viewBox="{x0} {y0} {w} {h}">{s}{over}</svg>'
    im=sable.raster(svg).copy(); im=shade(im); return im,1/(UNITS*px),(-x0*px,-y0*px),{k:((v-(x0,y0))*px if np.ndim(v) else v) for k,v in J.items()}
def save(fn,im):
    from PIL import Image
    rgb,a=im[...,:3].copy(),im[...,3]; inv=(a<.02).astype(np.uint8)   # bleed colour outwards: no white rim in the texture
    rgb[a<.02]=(.09,.082,.10); Image.fromarray((np.dstack((rgb,a)).clip(0,1)*255+.5).astype(np.uint8)).save(fn)
