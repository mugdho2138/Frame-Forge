ALT=os.environ.get("ALT")=="1"; QUAD={}
CLRW=((.62,.16,.10),(.03,.34,.44)); UNW=((.17,.045,.030),(.015,.20,.33))
def storyT(t):   # film time -> story time
    if ALT: return -5.6+(t-3.0)*1.0
    if t<4.75: return K(t,(0,.07),(1.25,TE),(1.9,TE+.55),(4.75,TE+3.4))
    if t<6.9: return -5.6+(t-3.0)*1.0
    if t<14: return K(t,(9.6,-.95),(10.5,0),(12.2,TE),(12.9,TE+.52),(14.,TE+1.55))
    return TE+1.55+(t-14)
def levels(t):   # river height against the car (car metres above its wheels), water inside
    lv=K(t,(14,.98),(20,1.00),(24.9,1.02),(28.9,1.05),(31.0,1.08),(33.2,1.22),(35.2,1.33),(36.3,1.44),(37.9,1.62),(38.4,1.15),(39.0,.78),(42.2,.78),(43.1,.90),(44.9,1.17),(45.7,1.12),(46.6,.80),(51.3,.86))
    li=K(t,(14,.30),(20,.36),(24.9,.54),(27.8,.70),(28.9,.765),(31.0,.79),(33.2,.98),(35.2,1.20),(36.3,1.32),(37.9,1.60),(38.4,1.0),(39.0,.55),(42.2,.55),(43.1,.62),(44.9,.95),(45.7,.84),(46.6,.58),(51.3,.66)); return lv,li
def state(t):
    T=storyT(t); p,R=car_at(T); lv=li=None
    if t>=14:
        lv,li=levels(t); s=t; R=rot(0,YAW)@rot(6.5+1.0*sin(s*1.25)+5*S(t,33,37.5)*(1-S(t,38,39)),0,-1.5+1.2*sin(s*.95)); u=S(t,14,15.2); p0=p.copy(); p=np.array((FC[0],-lv*KS+.022*sin(s*1.9),FC[1])); p[1]=p0[1]*(1-u)+p[1]*u
    if 2.0<t<4.8 and not ALT: u=S(t,2.0,2.9); p=np.array((FC[0]*u+p[0]*(1-u),p[1]*(1-u)+(-.80*KS+.02*sin(t*1.9))*u,FC[1]*u+p[2]*(1-u))); R=rot(0,YAW)@rot(5*u+(1-u)*math.degrees(math.asin(-R[1,2])) if 0 else 5+3*(1-u)*cos(t*3),0,1.2*sin(t)*u)
    if t>=51: s=t-51; q=ah(V0*.86*TE+V0*.86*.42+.3*s); p=np.array((q[0],-1.0*KS-min(4.95,1.0*s+.34*s*s),q[1])); R=rot(0,YAW)@rot(7+13*S(s,0,3),0,-4*S(s,0,2))
    return T,p,R,lv,li
def L_(p,R): return lambda x,y,z:(lambda:pt(p,R,(x,y,z)))
def turn(t,p,R,a,b,keys):   # one continuous turn between two views: heading runs once from A to B, never stops or comes back
    l=L_(p,R); u=(t-a)/(b-a); u=min(1,max(0,u)); s=u*u*u*(u*(6*u-15)+10); s=.55*s+.45*u*u*(3-2*u); (e0,h0,q0,f0),(e1,h1,q1,f1)=keys; em=np.array((-.02,1.30,.36)); e=(1-s)**2*np.array(e0)+2*s*(1-s)*em+s*s*np.array(e1); h=math.radians(h0+(h1-h0)*s); q=math.radians(q0+(q1-q0)*s); d=np.array((sin(h)*cos(q),sin(q),cos(h)*cos(q))); o=e+d*1.0
    return (np.array(l(*e)()),np.array(l(*o)()),f0+(f1-f0)*s+5*sin(pi*s))
hp=lambda e,a:(math.degrees(math.atan2(a[0]-e[0],a[2]-e[2])),math.degrees(math.atan2(a[1]-e[1],math.hypot(a[0]-e[0],a[2]-e[2]))))
def vw(e,a,f): h,q=hp(e,a); return (e,h-360 if h>90 else h,q,f)
PVA=((.33,1.30,-.13),(.29,1.13,.9),60); PVB=((.33,1.29,-.10),(.28,1.13,.9),58)
def cam_old(t,p,R):
    l=L_(p,R); a=lambda d,h,s=0.:(lambda v:(v[0],h,v[1]))(ah(d,s)); f=lambda d,s,h:(lambda v:(v[0],v[1]+h,v[2]))(on_road(d,s,0)); m=lambda d,h,q:tuple(np.array(a(d,h))*(1-q)+np.array(p)*q)
    if t<4.75 and not ALT: k=[(0,a(9.6,3.5,5.0),l(-.1,.75,.3),50),(.75,a(13.2,2.5,5.6),l(0,.75,.4),50),(1.35,a(16.0,1.7,5.4),l(0,.9,.4),48),(2.1,a(17.4,1.5,3.4),l(.1,1.1,.5),46),(2.95,l(.05,1.42,2.3),l(.22,1.12,0),50),(3.30,l(.0,1.27,1.02),l(.10,1.12,.0),56),(3.60,l(-.04,1.29,.40),l(-.85,1.14,.24),60),(3.92,l(.33,1.30,-.13),l(.29,1.13,.9),60),(4.05,l(.33,1.30,-.13),l(.29,1.13,.9),60),(4.75,l(.33,1.29,-.10),l(.28,1.13,.9),56)]; return path(t,k),"in" if t>3.22 else "out"
    if t<6.9: d=-V0*storyT(t); return path(t,[(3.0,f(63,1.5,4.6),f(38,-.5,1.2),50),(4.6,f(d+12.5,1.3,3.9),f(d-7,-.3,1.0),50),(5.7,f(d+7.2,.5,2.5),f(d-6,-.3,1.0),52),(6.45,l(.12,1.42,-3.1),l(.30,1.0,1.4),56),(6.9,l(.25,1.30,-1.9),l(.37,.7,1.2),58)]),"out"
    if t<14: return path(t,[(9.6,a(6.8,3.6,3.2),a(-3.5,3.4),50),(10.5,a(8.8,3.5,4.6),a(-.2,3.4),50),(11.2,a(12.2,2.9,6.0),l(0,.8,.2),48),(12.3,a(16.2,1.8,5.9),l(0,.9,.5),47),(13.2,a(17.2,1.25,5.0),l(0,.9,.4),44),(14.2,a(18.6,1.05,2.6),l(0,1.0,.4),42),(15.4,a(18.8,.95,.2),l(0,1.0,.4),42)]),"out"
    if t<21.1: return path(t,[(13.2,a(17.2,1.25,5.0),l(0,.9,.4),44),(14.2,a(18.6,1.05,2.6),l(0,1.0,.4),42),(15.4,a(18.8,.95,.2),l(0,1.0,.4),42),(16.8,l(-.4,1.30,3.6),l(.1,1.1,.3),44),(17.7,l(-.15,1.34,1.55),l(.32,1.12,-.1),50),(18.5,l(-.08,1.26,.74),l(.30,1.08,-.12),60),(18.95,l(-.04,1.29,.40),l(-.85,1.14,.20),60),(19.35,l(.33,1.30,-.13),l(.29,1.13,.9),60),(19.50,l(.33,1.30,-.13),l(.29,1.13,.9),60),(20.25,l(.33,1.29,-.10),l(.28,1.13,.9),58),(20.35,l(.33,1.29,-.10),l(.28,1.13,.9),58),(20.75,l(-.04,1.29,.42),l(-.85,1.14,.22),60),(21.1,l(.02,1.22,.92),l(.16,1.12,.0),54),(21.6,l(-.10,1.30,1.10),l(.10,1.0,.0),52)]),"in" if 17.95<t<21.45 else "out"
    if t<25.4: return path(t,[(20.75,l(-.04,1.29,.42),l(-.85,1.14,.22),60),(21.1,l(.02,1.22,.92),l(.16,1.12,.0),54),(21.6,l(-.15,1.55,1.35),l(.10,1.0,.0),52),(22.4,l(-.9,3.6,3.2),l(.05,.9,.1),50),(23.6,l(-2.2,8.2,6.0),l(-.1,.6,-.6),46),(24.6,l(-2.9,6.6,4.0),l(.0,.8,-.1),46),(25.4,l(-2.0,2.4,1.25),l(.2,1.05,-.1),52)]),"in" if t<21.45 else "out"
    if t<29.3: return path(t,[(24.6,l(-2.9,6.6,4.0),l(.0,.8,-.1),46),(25.4,l(-2.0,2.4,1.25),l(.2,1.05,-.1),52),(25.78,l(-1.30,1.36,.30),l(.45,1.0,-.18),62),(26.08,l(-.66,1.27,.30),l(.55,.96,-.18),70),(26.8,l(-.24,1.22,.33),l(.60,.94,-.22),80),(28.2,l(-.16,1.20,.32),l(.62,.94,-.20),76),(28.9,l(-.20,1.12,.32),l(.12,.80,.09),52),(29.4,l(-.17,1.04,.30),l(.13,.82,.09),44)]),"in" if t>25.98 else "out"
    if t<36.0: return path(t,[(30.5,l(-.17,1.06,.30),l(.13,.84,.09),44),(31.2,l(-.30,1.16,.32),l(.30,.95,-.12),62),(32.2,l(-.48,1.26,.24),l(.48,1.06,-.18),68),(34.4,l(-.44,1.33,.22),l(.46,1.14,-.16),62),(35.1,l(-.52,1.375,.02),l(.4,1.20,-.16),64),(35.45,l(-1.30,1.41,.04),l(.3,1.28,-.16),60),(36.0,l(-2.6,2.0,1.0),l(.2,1.30,-.1),54)]),"in" if t<35.22 else "out"
    if t<46.4: return path(t,[(35.45,l(-1.30,1.41,.04),l(.3,1.28,-.16),60),(36.0,l(-2.6,2.0,1.0),l(.2,1.30,-.1),54),(37.0,a(17.0,1.5,-3.2),a(12.3,.1),46),(37.9,a(17.4,1.15,1.2),a(12.6,.10,.4),44),(39.0,l(3.3,1.62,1.75),l(.62,1.08,-.08),42),(40.4,l(2.75,1.46,.75),l(.66,1.06,.10),41),(41.6,l(2.55,1.46,.55),l(.66,1.06,.12),41),(42.8,l(2.85,1.60,1.25),l(.62,1.08,.10),41),(43.9,l(2.65,1.60,.95),l(.64,1.12,.08),41),(45.0,l(2.35,1.62,.55),l(.66,1.17,.08),41),(46.4,l(2.6,1.50,.70),l(.62,1.08,.08),41),(47.6,l(2.45,1.42,.62),l(.62,1.06,.08),41)]),"out"
    if t<51.35: return path(t,[(45.0,l(2.35,1.62,.55),l(.66,1.17,.08),41),(46.4,l(2.6,1.50,.70),l(.62,1.08,.08),41),(47.6,l(2.45,1.42,.62),l(.62,1.06,.08),41),(48.4,l(2.35,1.42,.50),l(.66,1.06,.12),41),(49.2,l(2.65,1.48,.95),l(.72,1.05,.10),43),(50.4,l(4.1,1.55,2.2),l(.8,.98,.0),42),(51.35,l(4.3,1.15,2.5),l(.9,.75,.0),46)]),"out"
    s=t-51.35; e=swim(t); return path(t,[(51.35,l(4.3,1.15,2.5),l(.9,.75,.0),46),(51.85,(e[0]+3.0,-.9,e[2]+3.4),(e[0],e[1]+.1,e[2]),50),(52.6,(e[0]+2.0,-2.5,e[2]+4.2),(e[0]-.1,e[1]+.35,e[2]),50),(53.35,(e[0]+1.2,-3.2,e[2]+4.2),(e[0],e[1]-1.1,e[2]),50),(54.2,(PHO[0]+.45,PHO[1]+1.7,PHO[2]+3.0),(PHO[0]+.1,PHO[1]+.75,PHO[2]),44),(55.2,(PHO[0]+.18,PHO[1]+1.02,PHO[2]+2.5),(PHO[0]+.12,PHO[1]+.46,PHO[2]),40),(56.9,(PHO[0]+.10,PHO[1]+.92,PHO[2]+2.25),(PHO[0]+.12,PHO[1]+.44,PHO[2]),39)]),"under"
def camera(t,p,R):   # the turn grows out of the move before it
    n=cam_new(t,p,R)
    if ALT: return n
    w=1-S(t,3.16,3.45) if 2<t<3.5 else 1-S(t,18.40,18.72) if 17<t<18.8 else 0
    if w<=0: return n
    o=cam_old(t,p,R); q=[np.array(x_,dtype=float)*(1-w)+np.array(y_,dtype=float)*w for x_,y_ in zip(n[0],o[0])]; return (q[0],q[1],float(q[2])),n[1] if w<.5 else o[1]
def cam_new(t,p,R):
    if 3.20<=t<3.97 and not ALT and t<4.75: return turn(t,p,R,3.20,3.97,(vw((.0,1.27,1.02),(.10,1.12,.0),56),vw(*PVA))),"in"
    if 18.45<=t<19.45: return turn(t,p,R,18.45,19.45,(vw((-.08,1.26,.74),(.30,1.08,-.12),60),vw(*PVA))),"in"
    if 20.32<=t<21.22: return turn(t,p,R,20.32,21.22,(vw(*PVB),vw((.0,1.27,1.02),(.14,1.10,.0),54))),"in"
    l=L_(p,R); a=lambda d,h,s=0.:(lambda v:(v[0],h,v[1]))(ah(d,s)); f=lambda d,s,h:(lambda v:(v[0],v[1]+h,v[2]))(on_road(d,s,0)); m=lambda d,h,q:tuple(np.array(a(d,h))*(1-q)+np.array(p)*q)
    if t<4.75 and not ALT: k=[(0,a(9.6,3.5,5.0),l(-.1,.75,.3),50),(.75,a(13.2,2.5,5.6),l(0,.75,.4),50),(1.35,a(16.0,1.7,5.4),l(0,.9,.4),48),(2.1,a(17.4,1.5,3.4),l(.1,1.1,.5),46),(2.95,l(.05,1.42,2.3),l(.22,1.12,0),50),(3.20,l(.0,1.27,1.02),l(.10,1.12,.0),56),(3.92,l(.33,1.30,-.13),l(.29,1.13,.9),60),(4.05,l(.33,1.30,-.13),l(.29,1.13,.9),60),(4.75,l(.33,1.29,-.10),l(.28,1.13,.9),56)]; return path(t,k),"in" if t>3.22 else "out"
    if t<6.9: d=-V0*storyT(t); return path(t,[(3.0,f(63,1.5,4.6),f(38,-.5,1.2),50),(4.6,f(d+12.5,1.3,3.9),f(d-7,-.3,1.0),50),(5.7,f(d+7.2,.5,2.5),f(d-6,-.3,1.0),52),(6.45,l(.12,1.42,-3.1),l(.30,1.0,1.4),56),(6.9,l(.25,1.30,-1.9),l(.37,.7,1.2),58)]),"out"
    if t<14: return path(t,[(9.6,a(6.8,3.6,3.2),a(-3.5,3.4),50),(10.5,a(8.8,3.5,4.6),a(-.2,3.4),50),(11.2,a(12.2,2.9,6.0),l(0,.8,.2),48),(12.3,a(16.2,1.8,5.9),l(0,.9,.5),47),(13.2,a(17.2,1.25,5.0),l(0,.9,.4),44),(14.2,a(18.6,1.05,2.6),l(0,1.0,.4),42),(15.4,a(18.8,.95,.2),l(0,1.0,.4),42)]),"out"
    if t<21.2: return path(t,[(13.2,a(17.2,1.25,5.0),l(0,.9,.4),44),(14.2,a(18.6,1.05,2.6),l(0,1.0,.4),42),(15.4,a(18.8,.95,.2),l(0,1.0,.4),42),(16.8,l(-.4,1.30,3.6),l(.1,1.1,.3),44),(17.7,l(-.15,1.34,1.55),l(.32,1.12,-.1),50),(18.45,l(-.08,1.26,.74),l(.30,1.08,-.12),60),(18.6,l(-.08,1.26,.74),l(.30,1.08,-.12),60),(19.35,l(.33,1.30,-.13),l(.29,1.13,.9),60),(19.50,l(.33,1.30,-.13),l(.29,1.13,.9),60),(20.25,l(.33,1.29,-.10),l(.28,1.13,.9),58),(20.35,l(.33,1.29,-.10),l(.28,1.13,.9),58),(20.75,l(-.04,1.29,.42),l(-.85,1.14,.22),60),(21.1,l(.02,1.22,.92),l(.16,1.12,.0),54),(21.6,l(-.10,1.30,1.10),l(.10,1.0,.0),52)]),"in" if 17.95<t<21.45 else "out"
    if t<25.4: return path(t,[(21.0,l(.02,1.24,.90),l(.14,1.10,.0),54),(21.22,l(.0,1.27,1.02),l(.14,1.10,.0),54),(21.6,l(-.15,1.55,1.35),l(.10,1.0,.0),52),(22.4,l(-.9,3.6,3.2),l(.05,.9,.1),50),(23.6,l(-2.2,8.2,6.0),l(-.1,.6,-.6),46),(24.6,l(-2.9,6.6,4.0),l(.0,.8,-.1),46),(25.4,l(-2.0,2.4,1.25),l(.2,1.05,-.1),52)]),"in" if t<21.45 else "out"
    if t<29.3: return path(t,[(24.6,l(-2.9,6.6,4.0),l(.0,.8,-.1),46),(25.4,l(-2.0,2.4,1.25),l(.2,1.05,-.1),52),(25.78,l(-1.30,1.36,.30),l(.45,1.0,-.18),62),(26.08,l(-.66,1.27,.30),l(.55,.96,-.18),70),(26.8,l(-.24,1.22,.33),l(.60,.94,-.22),80),(28.2,l(-.16,1.20,.32),l(.62,.94,-.20),76),(28.9,l(-.20,1.12,.32),l(.12,.80,.09),52),(29.4,l(-.17,1.04,.30),l(.13,.82,.09),44)]),"in" if t>25.98 else "out"
    if t<36.0: return path(t,[(30.5,l(-.17,1.06,.30),l(.13,.84,.09),44),(31.2,l(-.30,1.16,.32),l(.30,.95,-.12),62),(32.2,l(-.48,1.26,.24),l(.48,1.06,-.18),68),(34.4,l(-.44,1.33,.22),l(.46,1.14,-.16),62),(35.1,l(-.52,1.375,.02),l(.4,1.20,-.16),64),(35.45,l(-1.30,1.41,.04),l(.3,1.28,-.16),60),(36.0,l(-2.6,2.0,1.0),l(.2,1.30,-.1),54)]),"in" if t<35.22 else "out"
    if t<46.4: return path(t,[(35.45,l(-1.30,1.41,.04),l(.3,1.28,-.16),60),(36.0,l(-2.6,2.0,1.0),l(.2,1.30,-.1),54),(37.0,a(17.0,1.5,-3.2),a(12.3,.1),46),(37.9,a(17.4,1.15,1.2),a(12.6,.10,.4),44),(39.0,l(3.3,1.62,1.75),l(.62,1.08,-.08),42),(40.4,l(2.75,1.46,.75),l(.66,1.06,.10),41),(41.6,l(2.55,1.46,.55),l(.66,1.06,.12),41),(42.8,l(2.85,1.60,1.25),l(.62,1.08,.10),41),(43.9,l(2.65,1.60,.95),l(.64,1.12,.08),41),(45.0,l(2.35,1.62,.55),l(.66,1.17,.08),41),(46.4,l(2.6,1.50,.70),l(.62,1.08,.08),41),(47.6,l(2.45,1.42,.62),l(.62,1.06,.08),41)]),"out"
    if t<51.35: return path(t,[(45.0,l(2.35,1.62,.55),l(.66,1.17,.08),41),(46.4,l(2.6,1.50,.70),l(.62,1.08,.08),41),(47.6,l(2.45,1.42,.62),l(.62,1.06,.08),41),(48.4,l(2.35,1.42,.50),l(.66,1.06,.12),41),(49.2,l(2.65,1.48,.95),l(.72,1.05,.10),43),(50.4,l(4.1,1.55,2.2),l(.8,.98,.0),42),(51.35,l(4.3,1.15,2.5),l(.9,.75,.0),46)]),"out"
    s=t-51.35; e=swim(t); return path(t,[(51.35,l(4.3,1.15,2.5),l(.9,.75,.0),46),(51.85,(e[0]+3.0,-.9,e[2]+3.4),(e[0],e[1]+.1,e[2]),50),(52.6,(e[0]+2.0,-2.5,e[2]+4.2),(e[0]-.1,e[1]+.35,e[2]),50),(53.35,(e[0]+1.2,-3.2,e[2]+4.2),(e[0],e[1]-1.1,e[2]),50),(54.2,(PHO[0]+.45,PHO[1]+1.7,PHO[2]+3.0),(PHO[0]+.1,PHO[1]+.75,PHO[2]),44),(55.2,(PHO[0]+.18,PHO[1]+1.02,PHO[2]+2.5),(PHO[0]+.12,PHO[1]+.46,PHO[2]),40),(56.9,(PHO[0]+.10,PHO[1]+.92,PHO[2]+2.25),(PHO[0]+.12,PHO[1]+.44,PHO[2]),39)]),"under"
BD=riverbed.__globals__; bedy=lambda x,z:-6.3+.28*np.sin(x*.5+np.sin(z*.4))+.10*np.sin(x*1.7+z*1.1)
PHO=(lambda q:np.array((q[0],float(bedy(q[0],q[1]))+.20,q[1])))(ah(15.0,3.9))
SWP=1.18; SW0=51.45
def swph(t): return (t-SW0)/SWP
_sv=np.linspace(0,1,401); _sp=.35+1.5*np.exp(-((_sv-.32)/.10)**2)+2.2*np.exp(-((_sv-.80)/.10)**2)-.15*np.exp(-((_sv-.58)/.08)**2); _si=np.concatenate([[0],np.cumsum((_sp[1:]+_sp[:-1])/2)]); _si/=_si[-1]
def swgo(t): q=swph(t); n=math.floor(q); return n+float(np.interp(q-n,_sv,_si))   # each stroke: a push from the pull, a bigger one from the kick
def swim(t):   # sinks a little out of the window, then breaststroke up to the light
    s=t-51.2; g=max(0,swgo(t)) if t>SW0 else 0; q=ah(V0*.86*TE+V0*.86*.42+.4,2.1+.20*s+.10*g); y=K(t,(50.95,-.30),(51.25,-1.15),(51.6,-1.80),(52.0,-1.95),(56,-1.95))+.86*g; return np.array((q[0],y,q[1]))
SWK=np.array([(0,.06,.93,.05,.0),(.10,.36,.80,.05,.0),(.22,.66,.36,.05,.0),(.34,.58,-.12,.06,.03),(.44,.32,-.32,.13,.15),(.53,.12,-.20,.24,.26),(.61,.13,.14,.31,.23),(.69,.16,.54,.34,.13),(.76,.12,.80,.30,.02),(.82,.08,.90,.17,-.05),(.90,.06,.93,.05,.0),(1,.06,.93,.05,.0)])
def swimpose(t):
    ph=swph(t)%1 if t>SW0 else 0;  crew.stick.SWIM=True; v=PCH(SWK[:,0],SWK[:,1:])(ph); u=S(t,51.25,SW0); hx_,hy_=v[0]*u+.34*(1-u),v[1]*u+.55*(1-u); crew.stick.ARML=float(np.clip(math.hypot(hx_-.20,hy_+.035)*1.05,.52,1.08)); return dict(turn=.10,mouth="o",open=.45+.25*S(ph,.5,.8),brow=.25,lift=.4,eyes="wide",gaze=(.10,.9),nod=.5,hl=(-hx_,hy_),hr=(hx_,hy_),fl=(-v[2],float(v[3])),fr=(v[2],float(v[3])),kl=1.,kr=-1.)
def legs(u,dep,c,p,R,t,yl,lev,d=None,at=None,extra=0.,dry=False):   # his real legs, seated, seen through the clear water
    H,W=u.shape[:2]; f=c.f; yy,xx=np.mgrid[:H:2,:W:2].astype('f4'); d2=dep[::2,::2]
    P0=np.array(c.proj(tuple(c.eye+f*2),W,H)[:2]); up=np.array((0,1.,0)); r_=np.cross(f,up); r_/=np.linalg.norm(r_); u_=np.cross(r_,f); kk=c.proj(tuple(c.eye+f*2),W,H)[2]*2; hy=c.eye[1]+d2*(f[1]+(-(yy-P0[1])/kk)*u_[1])
    sw=.012*sin(t*2.2); hero=[]
    for s_ in(-1,1):
        hip=(.37+.075*s_,.60,-.10); kn=(.37+.115*s_+sw*.5,.70,.27+.02*s_); ft=(.37+.10*s_+sw,.33,.50); hero.append([c.proj(pt(p,R,q),W,H) for q in(hip,kn,ft)])
    m=np.zeros((H,W),'f4')
    sf=cr.ImageSurface(cr.FORMAT_ARGB32,W,H); k=cr.Context(sf); k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_join(cr.LINE_JOIN_ROUND)
    at=drv(p,R,-.06) if at is None else at; X,Y,k0,Zm=c.proj(at,W,H); yb=c.proj(pt(p,R,(.37,.765,-.10)),W,H)[1]; hero=[[(X+s_*.095*k0*SC,yb-.03*k0*SC,0,Zm),b_,c_] for s_,(a_,b_,c_) in zip((-1,1),hero)]
    for gr,col in((.022,(.50,.62,.74)),(0,hx(INK)[:3])):
        for h_,n_,f_ in hero[::-1]:
            U=k0*SC; k.set_source_rgba(*col,1); k.set_line_width((.062+gr)*U); a,b,e=[np.array(q[:2]) for q in(h_,n_,f_)]
            q0=a+(b-a)*.72; q1=b+(e-b)*.28; k.move_to(*a); k.line_to(*q0); k.curve_to(*(q0+(b-q0)*.6),*(q1+(b-q1)*.6),*q1); k.line_to(*e); k.stroke(); k.save(); k.translate(*e); k.scale(.085*U+gr*U*.5,.05*U+gr*U*.5); k.arc(0,0,1,0,6.3); k.restore(); k.fill()
    im=np.frombuffer(sf.get_data(),'u1').reshape(H,sf.get_stride()//4,4)[:,:W].astype('f4').copy(); Zk=min(hero[0][1][3],hero[1][1][3])
    mx=xx[0]*0; gx,gy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); w_=W*.005; im=cv2.remap(im,gx+w_*np.sin(gy/W*42+t*5),gy+w_*.6*np.sin(gx/W*30+t*4),cv2.INTER_LINEAR)
    occ=((hy>lev+.045)&(d2<Zk+(-.20 if t<26.15 else .10))).astype('f4'); occ=cv2.GaussianBlur(cv2.morphologyEx(cv2.resize(occ,(W,H)),cv2.MORPH_CLOSE,np.ones((5,5),'u1')),(0,0),max(.8,W/700))
    wl=wline(gx,yl,k0,t) if not dry else gx*0+yb-.02*k0*SC
    if d is not None:   # the rest of his jacket, under the surface
        b=u.copy(); man(b,np.where(cv2.resize(occ,(W,H))>.5,-9,9e3).astype('f4'),c,at,spin(lap(d),np.clip(ang(c,p,R)*.8+extra,-.6,.6)),bias=.1); q=np.clip((gy-wl)/(W*.006),0,1)*np.clip(1-(gy-yb-.02*k0*SC)/(W*.01),0,1)*(.80-.45*np.clip((gy-wl)/(H*.30),0,1)); b2=cv2.remap(b,gx+w_*np.sin(gy/W*42+t*5),gy,cv2.INTER_LINEAR); ch=(np.abs(b.astype('i2')-u).max(2)>0).astype('f4'); q=(q*cv2.GaussianBlur(ch,(0,0),1))[...,None]; u[:]=(u*(1-q)+(b2*np.array((.62,.80,.88),'f4')+np.array((4,14,22),'f4'))*q).clip(0,255).astype('u1')
    vis=np.clip((gy-wl)/(W*.006),0,1)*(1-occ); far=np.clip((gy-wl)/(H*.40),0,1); al=im[...,3]/255*vis*(1. if dry else .90-.35*far)
    col=im[...,2::-1]*.86+np.array((8,24,38),'f4')*(im[...,3:]/255); base=u.astype('f4'); rgb=np.where(im[...,3:]>0,col/np.maximum(im[...,3:]/255,1e-3),0); u[:]=np.clip(base*(1-al[...,None])+rgb*al[...,None],0,255).astype('u1')
def spray(c,p,R,t,pw):   # thin jets round the door seal: straight out, then falling
    def f(k):
        k.set_line_cap(cr.LINE_CAP_ROUND)
        for j,((x,y,z),n,l) in enumerate((((.80,.985,.20),15,.26),((.80,.985,.02),12,.22),((.80,.80,.24),10,.22))):
            X,Y,kk,_=c.proj(pt(p,R,(x,y,z)),W,H)
            for i in range(n):
                g=np.random.default_rng(j*100+i); a=pi+g.uniform(-.55,.40); q=l*g.uniform(.5,1.)*KS*.62*pw; vx,vy=cos(a)*q*kk,sin(a)*q*kk*.6; wd_=W*g.uniform(.0014,.0036); k.move_to(X,Y); k.curve_to(X+vx*.4,Y+vy*.5,X+vx*.75,Y+vy*.7+q*kk*.10,X+vx,Y+vy+q*kk*.42); k.set_line_width(wd_); k.set_source_rgba(.88,.97,1,.35+.25*g.random()); k.stroke()
                for m in range(4): s_=((t*3.2+g.random())%1); xx=X+vx*s_*1.15; yy=Y+vy*s_+q*kk*.55*s_*s_; k.arc(xx,yy,wd_*g.uniform(.5,1.1),0,6.3); k.set_source_rgba(.95,1,1,.9*(1-s_*.5)); k.fill()
            g_=cr.RadialGradient(X,Y,0,X,Y,.07*kk); g_.add_color_stop_rgba(0,1,1,1,.55*pw); g_.add_color_stop_rgba(1,1,1,1,0); k.set_source(g_); k.arc(X,Y,.07*kk,0,6.3); k.fill()
    return f
def pushers(c,at,h1,h2,strain):
    X0,Y0,k0,_=c.proj(at,W,H); U=k0*SC
    def f(k):
        k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_join(cr.LINE_JOIN_ROUND)
        for (sx,sy),h,bn in(((.17,1.06),h1,.10),((.10,1.00),h2,.12)):
            x0,y0_=X0+sx*U,Y0-sy*U; x1,y1=X0+h[0]*U,Y0-(h[1]+.93)*U; mx,my=(x0+x1)/2-.02*U,(y0_+y1)/2+bn*U*(1.3-.5*strain)
            for gr,col in((.016,(.56,.62,.72)),(0,hx(INK)[:3])): k.set_source_rgba(*col,1); k.set_line_width((.046+gr)*U); k.move_to(x0,y0_); k.curve_to(x0+(mx-x0)*.7,y0_+(my-y0_)*1.1,mx+(x1-mx)*.3,my+(y1-my)*.1,x1,y1); k.stroke(); k.arc(x1,y1,(.044+gr/2)*U,0,6.3); k.fill()
    return f
def timer(u,c,p,t):
    a=S(t,22.5,23.0)*(1-S(t,24.2,24.6)); 
    if a<=0: return
    X,Y,kk,_=c.proj(p+np.array((0,3.1,0)),W,H); r=W*.105; n=60-int((t-22.6)*10)
    def f(k): k.arc(X,Y,r,0,6.3); k.set_source_rgba(.05,.07,.10,.82*a); k.fill(); k.set_line_width(r*.15); k.set_line_cap(cr.LINE_CAP_ROUND); k.arc(X,Y,r*.84,-pi/2,-pi/2+2*pi*max(.02,n/60)); k.set_source_rgba(1,.36,.20,a); k.stroke(); k.push_group(); text(k,f"0:{n:02d}" if n<60 else "1:00",X,Y+r*.20,r*.56,"ffffff","Archivo Black"); k.pop_group_to_source(); k.paint_with_alpha(a)
    sprite(u,f,X-r*1.3,Y-r*1.3,X+r*1.3,Y+r*1.3)
BQ=np.random.default_rng(9); BA=BQ.random((900,6))
def bubbles_now(t,srcs):   # rising 0.3 m/s to 0.5 m/s, wobbling, growing as pressure drops
    P_=[]; R_=[]; i=0
    for src,n,rate,sp,rs in srcs:
        g=BA[i:i+n]; i+=n; age=((t*rate+g[:,0])%1)/rate; v=.45+.55*g[:,1]; c0=np.array([src(t-a) for a in age]); y=c0[:,1]+v*age; P_.append(np.c_[c0[:,0]+(g[:,2]-.5)*sp+.05*np.sin(age*9+g[:,3]*6),y,c0[:,2]+(g[:,4]-.5)*sp+.05*np.cos(age*8+g[:,5]*6)]); R_.append((rs[0]+(rs[1]-rs[0])*g[:,5]**3)*(1+.12*age)*(y<-.05)+1e-5)
    BU.put(np.concatenate(P_),np.concatenate(R_),(1,.78,1))
PS=.72
def finger_(u,c,a,b,*k):
    if min((np.array(q)-c.eye)@c.f for q in(a,b))>.17: finger(u,c,a,b,*k)
    else: HB.append(round(TNOW[0]*FPS,2))
HB=[]
def hand0(u,c,p,R,ph,PHR,t):   # left hand stays on the wheel, right hand holds the phone from behind
    w0=np.array((.37,.93,.305)); rim=lambda a:w0+rot(-24)@np.array((.182*cos(a),.182*sin(a),-.012)); finger_(u,c,pt(p,R,tuple(rim(math.radians(152)-pi+pi if 0 else math.radians(28)))),pt(p,R,(.66,.66,.02)),.034,.034)
    q=np.array(ph)+PHR@np.array((.050,-.090,-.022))*PS/.72*.72; finger_(u,c,tuple(q),pt(p,R,(.13,.70,.0)),.034,.040)
def thumb(u,c,ph,PHR):
    if min((np.array(ph)+PHR@np.array(v)*PS-c.eye)@c.f for v in((.112,-.118,.0),(.058,-.088,.016)))<.12: return
    a,b=[c.proj(tuple(np.array(ph)+PHR@np.array(v)*PS),W,H) for v in((.112,-.118,.0),(.058,-.088,.016))]
    def f(k): k.set_line_cap(cr.LINE_CAP_ROUND); k.set_source_rgba(*hx(INK)); k.set_line_width(.024*a[2]); k.move_to(a[0],a[1]); k.curve_to(a[0]+(b[0]-a[0])*.2,b[1],b[0],b[1],b[0],b[1]); k.stroke()
    sprite(u,f,0,0,W,H)
def frame(t):
    if 6.95<t<9.55 or 29.42<t<30.48: return None
    if ALT and not 3.0<=t<4.8: return None
    TNOW[0]=t; T,p,R,lv,li=state(t); (e,a,fv),mode=camera(t,p,R); e=np.array(e); k51=S(t,50.95,51.45) if t>38 else 1-S(t,35.25,36.0) if t>34 else 0.; k51=S(t,17.4,17.95)*(1-S(t,21.45,21.95)) if 17<t<22.5 else S(t,2.70,3.40) if 2.5<t<4.75 and not ALT else k51; e[1]=e[1] if mode=="in" and not (17<t<22.5 or 2.5<t<4.75 and not ALT) else (.26+math.log1p(math.exp((e[1]-.26)*9))/9)*(1-k51)+e[1]*k51; under=bool(t>50.9 and e[1]<0); WA[0]=storyT(t)*V0/(.34*KS); inn=mode=="in"; c=Cam(tuple(e),tuple(a),fv,0,max(1.,float(np.linalg.norm(a-e)))); crew.stick.NOARM=False
    car="car0" if T<0 else "car1"; win=.80*S(t,40.75,41.45)*(1-S(t,41.95,42.6)) if t<44 else S(t,48.30,49.10) if t>48 else 0.
    use_car(car,p,R,0. if T>TE*.6 else -99,None if li is None else (li-lv)*KS,win); B.put("railok" if T<0 else "railbad"); water_now(t,T,p,R,.75 if t<51.4 else .9,True,(.62 if t<4.8 else .62-.40*S(t,13.5,17) if t<36 else .22+.4*S(t,36,37)*(1-S(t,38,38.6)))*(1-S(t,45.6,46.4))*(1-S(t,51,51.6)))
    if li is not None and t<51.3: pool_now(t,p,R,(li-lv)*KS)
    if T>=TE: do_splash(T,p,R)
    if 0<=T<1.6:
        g=np.random.default_rng(3); n=150; v=g.normal(0,1,(n,3))*np.array((1.5,1.3,1.5))+np.array((UD[0]*6.5,2.2,UD[1]*6.5)); q0=np.array((HIT[0],3.4,HIT[1]))+g.normal(0,1,(n,3))*np.array((.9,.25,.4)); q=q0+v*T; q[:,1]-=4.9*T*T; r=g.uniform(.010,.045,n); r[q[:,1]<-.1]=1e-4; DB.put(q,r,(1,.6,1.2))
    if inn or t>=14 and t<51:
        kl=max(1-S(t,24.9,25.4),S(t,26.12,26.5)) if t<30 else max(1-S(t,34.2,34.7),S(t,36.4,37.2)); c0=np.array(pt((0,0,0),np.eye(3),(-.55,1.36,.12))); B.put("lampin",p,R,1.,lambda q,n:(c0+(q-c0)*max(kl,1e-3),n)) if kl<.999 else B.put("lampin",p,R)
    duckp=None
    if li is not None and 24.6<t<49.35:
        u=S(t,31.6,33.4)*(1-S(t,36,38)); dl=pt(p,R,(.13+.20*u,0,.09+.29*u)); duckp=np.array((dl[0]+.02*sin(t*.9),(li-lv)*KS+.018+.006*sin(t*2.7),dl[2])); B.put("duck",duckp,rot(4*sin(t*2.1),YAW+30+9*sin(t*.7),5*sin(t*1.7)))
    DKP[0]=duckp
    if 49.35<=t<51.6:   # the little one goes out first
        u=S(t,49.4,50.1); a0=np.array(pt(p,R,(.55,1.05,.05))); b0=np.array(pt(p,R,(1.75,0,.55))); b0[1]=.02+.02*sin(t*2.7); duckp=a0*(1-u)+b0*u+np.array((0,.38*sin(pi*u),0)); B.put("duck",duckp,rot(14*sin(pi*u),YAW+100,8*sin(t*3)))
    ph=None
    if 3.3<t<4.8 or 18.7<t<20.9:
        r0=S(t,3.3,3.7) if t<5 else S(t,18.6,19.1)*(1-S(t,20.55,20.95)); ph=np.array(pt(p,R,(.316,1.205-.30*(1-r0),.115))); PHR=R@rot(4+2*sin(t*1.3),180-7+2*sin(t*1.1),-3); B.put("phone",ph,PHR,PS)
    if t>=51.3:
        sh=lambda q:swim(max(q,51.2))+np.array((.03,.62,.05)); cr0=lambda q:np.array(pt(*state(max(q,51.01))[1:3],(.2,1.45,-.3))); bubbles_now(t,((sh,150,.55,.10,(.006,.026)),(cr0,420,.42,1.3,(.008,.045)),(lambda q:PHO+np.array((.05,.08,0)),26,.33,.05,(.006,.014)))); B.put("phone",PHO,rot(-52,12,12),1.45)
        def wag(q,n): x=q[:,0]; return np.c_[q[:,0],q[:,1],q[:,2]+.10*np.clip((x+.05)/.5,0,1.6)**2*sin(t*7.5-1.0)+.02*np.sin(x*5-t*7.5)],n
        fx=K(t,(53.2,1.9),(54.3,.75),(55.0,.36),(55.25,.31),(55.45,.37),(56.9,.40)); B.put("fish",PHO+np.array((fx,.62+.02*sin(t*2.1),.05)),rot(0,14,14+3*sin(t*2)),.92,wag); B.put("fishes",PHO+np.array((-.25*(t-54),0,0)),None)
    if T>TE*.6 and not under: water(*DEEP,0 if True else 0,1.,1 if e[1]<0 and mode!="in" else 0)
    else: water(*(UNW if under else DEEP),0,1.,1)
    if inn: water(*CLRW,0,.8,0)
    q_=max(S(t,17.6,18.3)*(1-S(t,21.1,21.75)),S(t,25.7,26.35)*(1-S(t,34.9,35.5)))
    if (inn or q_>0) and not under and t>14: cl_=lambda i:tuple(np.array(DEEP[i])*(1-q_)+np.array(CLRW[i])*q_); water(cl_(0),cl_(1),0,1-.2*q_,0)
    lk=look(sun=(.15,.90,.25),sc=(17,15,12)) if under else SUN; dpth=max(0,-e[1]) if under else 0
    u,dep=show(c,t,lk,(1.62 if e[1]<0 else 1.1) if under else (1.05+.70*q_ if t>14 else 1.05+.70*S(t,2.9,3.5) if t<5 else 1.75 if inn else 1.05),int(t*FPS+.5),ink=.10)
    # ------------------------------------------------ ink people
    if under:
        if e[1]<0: u=rays(u,.20)
        if t<54.4: q=swim(t); man(u,None,c,tuple(q),spin(P("hero",**swimpose(t)),(.42-.16*S(t,51.6,53.2)+.035*sin(swph(t)*2*pi))+1.95*(1-S(t,51.0,51.85))),None,(.88,.98,1.0),bias=0) if q[1]<.1 else None; crew.stick.ARML=.66; crew.stick.SWIM=False
    elif t<4.75 or 14<=t<21.7 or 9.5<t<14:
        if inn:
            pov=3.55<t<4.8 or 18.93<t<20.80
            if pov: d=None
            elif t<3.7: d=pose('hero',t,dict(SCR,turn=-.1,hl=(-.36,.0+.03*sin(t*21)),hr=(.36,.0-.03*sin(t*21))))
            elif t>20: d=pose('hero_car',t,dict(turn=-.1,mouth='o',open=.7,brow=1,lift=.9,eyes='wide',gaze=(-.3,-.1),sweat=1,hl=(-.36,.0),hr=(.2,-.1)))
            elif ph is not None and t>2.9: sm=K(t,(18.7,1),(19.9,.8),(20.3,0)) if t>5 else 0; d=pose("hero_car",t,dict(turn=-.3+.1*S(t,20,20.4),mouth="smile" if sm>.4 else "flat" if t<20.5 else "o",open=.6,brow=.2+.8*(1-sm),lift=.4+.5*(1-sm)*S(t,20,20.6),lids=.12,eyes="wide" if t>20.4 else "dot",gaze=(-.75,-.25),sweat=1,hl=(-.36,.0),hr=(.2,-.1)))
            else: d=pose("hero_car",t,dict(turn=-.15-.15*S(t,18.5,19),mouth="smile",brow=.5,lift=.3+.2*sin(t*1.5),lids=.35-.2*S(t,18.3,18.7),gaze=(-.3-.4*S(t,18.5,18.8),-.1-.2*S(t,18.5,18.8)),sweat=1,hl=(-.36,-.18+.02*sin(t*2)),hr=(.24+.05*S(t,18.4,18.8),-.20-.12*S(t,18.4,18.9))))
            nr=(np.array(ph)-c.eye)@c.f if ph is not None else 9; m=None
            if ph is not None: 
                bl=u.copy(); D=dep.copy(); D[(np.abs(dep-nr)<.16)]=1e4; hand0(bl,c,p,R,ph,PHR,t); soft=cv2.GaussianBlur(bl,(0,0),max(.8,W/330)); mk_=np.zeros(dep.shape,'u1'); cv2.fillConvexPoly(mk_,np.array([c.proj(tuple(np.array(ph)+PHR@np.array((x_,y_,0.))*PS),W,H)[:2] for x_,y_ in((-.099,.185),(.099,.185),(.099,-.185),(-.099,-.185))]).astype('i4'),1); m=(mk_>0)&(np.abs(dep-nr)<.22); m=cv2.morphologyEx(m.astype("u1"),cv2.MORPH_CLOSE,np.ones((7,7),"u1")); mf=cv2.GaussianBlur(m.astype("f4"),(0,0),W/900)[...,None]; u=np.ascontiguousarray((u*mf+soft*(1-mf)).astype("u1")); q=np.array(ph); QUAD[round(t*FPS)]=[[float(v) for v in c.proj(tuple(q+PHR@np.array((x_,y_,.0132))*PS),W,H)[:2]] for x_,y_ in((-.080,.169),(.080,.169),(.080,-.169),(-.080,-.169))]; json.dump(QUAD[round(t*FPS)],open(f"{OUT}/{round(t*FPS):05d}.json","w")); thumb(u,c,ph,PHR)
            if d is not None:
                driver(u,dep,c,p,R,d,bias=.05,roof=False)
        else:
            w2=t>21.3; calm=S(t,14.4,16.2) if not w2 else .7; s_=.03*sin(t*21)*(1-calm); d=pose("hero",t,dict(SCR,mouth="shout" if calm<.35 else "o" if calm<.8 else "smile",open=1-.5*calm,brow=1-.4*calm,lift=.8-.4*calm,turn=.3-.4*calm if t>9 else .3-.4*S(t,1.9,3),hl=(-.36,.26-.42*calm+s_),hr=(.36,.26-.42*calm-s_),gaze=(.3*(1-calm),-.4*(1-calm))) if t>9 else dict(SCR,hl=(-.36,.26+s_-.3*S(t,2.2,3)),hr=(.36,.26-s_-.3*S(t,2.2,3)))); d=pose("hero_car",t,dict(turn=-.15,mouth="o",open=.6,brow=1,lift=.9,eyes="wide",gaze=(-.5,-.2),sweat=1,hl=(-.36,.0),hr=(.2,-.1))) if w2 else pose("hero_car",t,dict(turn=-.15,mouth="smile",brow=.5,lift=.4,lids=.12+.23*S(t,17.0,17.9),eyes="dot",gaze=(-.3,-.1),sweat=1,hl=(-.36,-.18),hr=(.24,-.20))) if t>16.9 else d; driver(u,dep,c,p,R,d,bias=.26)
    elif t<25.65 and t>21: driver(u,dep,c,p,R,pose("hero",t,dict(turn=.2,mouth="sad",brow=1,lift=.8,eyes="wide",gaze=(.2,.5),hl=(-.36,.1+.1*sin(t*5)),hr=(.36,.1-.1*sin(t*5)))),bias=.26); timer(u,c,p,t)
    elif 25.2<t<29.4:
        st=.5+.5*sin((t-26.2)*2*pi/1.0) if t>26.2 else S(t,25.9,26.2); st*=1-S(t,28.6,29.0); at=np.array(drv(p,R))+R@np.array((.02+.05*st,0,0)); at=tuple(at); X0,Y0,k0,_=c.proj(at,W,H); hh=lambda q:(lambda v:((v[0]-X0)/k0/SC,(Y0-v[1])/k0/SC-.93))(c.proj(pt(p,R,q),W,H)); crew.stick.NOARM=inn or t>25.55; yl_=c.proj((pt(p,R,(.37,1,-.1))[0],(li-lv)*KS,pt(p,R,(.37,1,-.1))[2]),W,H)[1]
        driver(u,dep,c,p,R,pose("hero_car",t,dict(turn=.5,mouth="teeth",brow=-.9,lift=.05+.1*st,lids=.10+.30*st,eyes="wide" if st<.5 else "dot",gaze=(.85,-.15),sweat=1,hl=(0,-.25),hr=(0,-.25))),bias=.1 if inn else .26,roof=not inn,extra=.06+.10*st,at=at,noocc=None,cut=(min(yl_,c.proj(pt(p,R,(.37,.765,-.10)),W,H)[1]) if inn or t>25.8 else None)); crew.stick.NOARM=False
        yq=min(yl_,c.proj(pt(p,R,(.37,.765,-.10)),W,H)[1]) if inn or t>25.5 else 0
        if yq: legs(u,dep,c,p,R,t,yq,(li-lv)*KS,None,at,.06+.10*st)
        if inn or t>25.55: sprite(u,spray(c,p,R,t,S(t,26.0,26.6)*(1-.5*S(t,28.6,29))),0,0,W,H); sprite(u,pushers(c,at,hh((.77,1.02,.0)),hh((.77,.84,.06)),st),0,0,W,H)
    elif 30.4<t<36.6 and (inn or t<35.36):
        w1=S(t,33.0,34.6); no_=S(t,34.72,34.85)*(1-S(t,35.15,35.3)); tr=.15+.42*sin((t-34.8)*2*pi*2.6)*no_; d=pose("hero_car",t,dict(turn=tr,mouth="flat" if t<32.2 else "sad" if t<34.75 else "o",open=.7,brow=.2+.8*w1,lift=.2+.7*w1,lids=.35-.3*w1,eyes="wide" if t>33.6 else "dot",gaze=(.75-.5*no_,-.35+.5*w1),sweat=1,hl=(-.30,-.20+.30*w1),hr=(.30,-.18+.30*w1))); yl=c.proj((pt(p,R,(.37,1,-.1))[0],(li-lv)*KS,pt(p,R,(.37,1,-.1))[2]),W,H)[1]; driver(u,dep,c,p,R,d,bias=.12,roof=False,cut=yl); legs(u,dep,c,p,R,t,yl,(li-lv)*KS,d)
    elif 36.6<=t<38.6: pass
    elif 38.4<t<51.35:
        up=S(t,42.6,45.0)*(1-S(t,45.5,46.2)); belt=S(t,46.95,47.45); outw=S(t,50.2,51.1); q=t
        who="hero_car" if belt<.55 else "hero"; d0=dict(turn=.25,mouth="flat",brow=.3,lift=.4,gaze=(.5,-.35),sweat=1,hl=(-.32,-.15),hr=(.34,.02))
        if t<40: d0.update(gaze=(.6,-.5),mouth="o",open=.4)
        elif t<42.3: d0.update(mouth="smile",brow=.1,gaze=(.6,-.2),hr=(.38,.10))
        elif t<45.6: d0.update(mouth="teeth",brow=1.-1.5*up,lift=.9-.5*up,eyes="wide",gaze=(.6,.1+.4*up),hl=(.05+.2*up,.16+.05*sin(t*9)*up),hr=(.40,.22+.05*sin(t*9+2)*up))
        elif t<48.2: d0.update(mouth="flat" if t<46.9 else "smile",brow=-.4,gaze=(.1,-.6 if t<47.6 else -.2),turn=.05,hl=(-.30,-.2),hr=(.05+.05*belt,-.30+.05*belt))
        elif t<49.4: d0.update(mouth="smile",brow=-.2,gaze=(.7,-.2),hr=(.42,-.05))
        else: d0.update(mouth="teeth" if t>50.2 else "smile",brow=-.4,lift=.3,gaze=(.8,-.1),hl=(-.30+.55*S(t,49.3,49.6)*(1-S(t,49.9,50.2)),.05),hr=(.46,.06-.22*outw),turn=.35)
        if t<49.95: driver(u,dep,c,p,R,pose(who,t,d0),bias=.26,mask=winmask(c,p,R,dep)[0]); u=glass(u,c,p,R,dep,win)
        else:
            g0=np.array(drv(p,R,-.06)); o1=S(t,49.95,50.42); o2=min(1,max(0,(t-50.38)/.50)); a1=np.array(pt(p,R,(.80,.98,.06))); a1[1]-=.40*SC; at=g0*(1-o1)+a1*o1
            if o2>0: at=at+R@np.array((1.15*o2,0,.35*o2)); at[1]+=.55*o2-2.35*o2*o2
            ang_=.10+.30*o1+2.05*S(o2,.05,.95); k_=lambda dr:(lambda k:(k.save(),k.rectangle(-3,-4,6,3.485),k.clip(),dr(k),k.restore())); yw=int(np.clip(c.proj((at[0],.02+.02*sin(t*3),at[2]),W,H)[1],0,H)); D=np.full(dep.shape,9e3,'f4'); D[yw:]=-9
            if o2<=.02: mk=winmask(c,p,R,dep)[0]; hs=int(np.clip(c.proj(pt(p,R,(.80,.965,.06)),W,H)[1],0,H)); D[hs:]=np.where(mk[hs:]>0,D[hs:],-9)
            u=glass(u,c,p,R,dep,win); dd=dict(d0); (dd.update(hl=(-.20,.62),hr=(.20,.62),mouth="o",open=.5,brow=.5,eyes="wide",gaze=(0,.8)) if o2>.15 else dd.update(hl=(-.40,.10),hr=(.44,.02))); body=pose("hero",t,dd) if o2>.02 else k_(pose("hero",t,dd))
            if o2>.02: stick_=crew.stick; stick_.SWIM=True; stick_.ARML=.86; dd.update(fl=(-.08,.02),fr=(.08,-.02)); body=pose("hero",t,dd)
            man(u,D,c,tuple(at),spin(body,ang_),bias=.5); crew.stick.SWIM=False; crew.stick.ARML=.66
            s_=t-50.74
            if 0<s_<.5:
                e_=np.array(pt(p,R,(1.85,0,.38))); X_,Y_,kk,_=c.proj((e_[0],.02,e_[2]),W,H)
                def spl_(k):
                    g=np.random.default_rng(5)
                    for n in range(150): a_=g.uniform(-1.25,1.25); v=g.uniform(1.2,4.2); x=X_+kk*sin(a_)*v*s_*.8; y=Y_-kk*(cos(a_)*v*s_-4.9*s_*s_); r=kk*g.uniform(.008,.034)*(1.2-s_); k.arc(x,y,r,0,6.3); k.set_source_rgba(.93,.98,1,.92); k.fill()
                    for q_,al in((.55,.75),(.35,.95)): k.save(); k.translate(X_,Y_); k.scale(kk*(q_+1.3*s_),kk*(q_+1.3*s_)*.28); k.arc(0,0,1,0,6.3); k.restore(); g_=cr.RadialGradient(0,0,0,0,0,1); [g_.add_color_stop_rgba(o_,1,1,1,al*max(0,1-s_*2.)*v_) for o_,v_ in((0,.35),(.6,.5),(.85,1),(1,0))]; k.set_source(g_); k.fill()
                sprite(u,spl_,0,0,W,H)
    b_=0
    if b_>0:
        g=np.random.default_rng(4); tt=t-51.0
        def rush(k):
            k.set_source_rgba(.86,.96,.97,.80*b_); k.paint()
            for i in range(150):
                x,y,r,v=g.random()*W,g.random()*1.5*H,W*(.006+.06*g.random()**3),H*(1.0+1.3*g.random()); yy=(y-v*tt)%(1.5*H)-.2*H; q=cr.RadialGradient(x-r*.3,yy-r*.3,r*.1,x,yy,r); q.add_color_stop_rgba(0,1,1,1,.95*b_); q.add_color_stop_rgba(.75,.80,.95,.96,.45*b_); q.add_color_stop_rgba(1,1,1,1,.85*b_); k.set_source(q); k.arc(x,yy,r,0,6.3); k.fill()
        sprite(u,rush,0,0,W,H)
    if 0<=T<.9: cen=np.array((HIT[0],3.2,HIT[1])); u=puff(u,c,cen+np.array((UD[0],0,UD[1]))*T*1.5,(1.0+T,.3+.4*T,.6+T*.4),46,(.80,.74,.64),.15*(1-T/.9),(.25,.6+T*.5),mask=dep>float((cen-c.eye)@c.f)-1.0)
    if 0<T-TE<1.7 and not inn: s=T-TE; q=ah(V0*.86*TE+1.9+s); u=puff(u,c,(q[0],.5+.5*s,q[1]),(1.1+.7*s,.30+.35*s,1.0+.6*s),110,(1,1,1),.17*(1-s/1.7)**.8,(.14,.42+.45*s),3)
    return u
