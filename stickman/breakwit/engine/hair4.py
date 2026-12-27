"""Real-looking hair: soft tapered locks that flow from a parting, shaded along their length, with fine strands."""
from hero2 import *
def flow(p,L,P):
    k=p.k; T=P.turn*.03; g=np.random.default_rng(3); h=np.array(RGB(L.hair)); S=np.linspace(0,1,22)
    def line(r,c1,c2,t): r,c1,c2,t=map(lambda q:np.array(q,float),(r,c1,c2,t)); s=S[:,None]; return r*(1-s)**3+3*c1*s*(1-s)**2+3*c2*s*s*(1-s)+t*s**3
    def lock(r,c1,c2,t,w): C=line(r,c1,c2,t); d=np.gradient(C,axis=0); n=np.c_[-d[:,1],d[:,0]]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); wd=w*np.clip(.62+.9*S,0,1)*(1-S**2.6)**.80; return C,n,wd
    def shape(q,gr=0):
        C,n,wd=q; A=C+n*(wd+gr)[:,None]; B=C-n*(wd+gr)[:,None]; k.move_to(*A[0]); [k.line_to(*v) for v in A[1:]]; k.line_to(*(C[-1]+(C[-1]-C[-2])*.35)); [k.line_to(*v) for v in B[::-1]]; k.close_path()
    J=lambda a:(a[0]+g.uniform(-.008,.008),a[1]+g.uniform(-.008,.008)); O=(.075,.375)
    back=[]
    for t,c in (((-.318,-.100),(-.40,.16)),((-.352,-.045),(-.42,.22)),((-.380,.030),(-.44,.28)),((-.395,.115),(-.43,.34)),((-.392,.205),(-.40,.40)),((-.360,.300),(-.34,.46)),((.318,-.100),(.40,.16)),((.350,-.045),(.42,.22)),((.378,.035),(.43,.28)),((.390,.120),(.42,.34)),((.382,.215),(.38,.41)),((.345,.310),(.31,.46))):
        back.append(lock(O,(O[0]*.4+c[0]*.45,.50),c,J(t),.070))
    top=[lock((.06,.25),(-.10,.42),(-.25,.50),J((-.325,.415)),.075),lock((.06,.25),(-.02,.46),(-.14,.55),J((-.235,.505)),.075),lock((.07,.25),(.02,.47),(-.03,.58),J((-.120,.560)),.072),lock((.08,.25),(.12,.47),(.08,.58),J((-.005,.585)),.066),lock((.09,.25),(.17,.44),(.24,.54),J((.300,.470)),.075),lock((.09,.25),(.13,.47),(.17,.56),J((.205,.545)),.066)]
    fr=[lock(O,(-.12,.46),(-.33,.36),J((-.318,.055)),.066),lock(O,(-.09,.45),(-.27,.35),J((-.262,.095)),.066),lock(O,(-.05,.44),(-.20,.35),J((-.200,.075)),.064),lock(O,(.00,.43),(-.13,.34),J((-.130,.118)),.062),lock(O,(.03,.42),(-.06,.33),J((-.068,.098)),.058),lock(O,(.06,.41),(.01,.32),J((-.004,.142)),.052),
        lock(O,(.18,.46),(.335,.35),J((.320,.050)),.064),lock(O,(.16,.45),(.28,.34),J((.268,.100)),.060),lock(O,(.13,.43),(.21,.33),J((.206,.085)),.056),lock(O,(.10,.41),(.13,.32),J((.140,.128)),.050)]
    mv=lambda Q,a:[(C+np.array([a,0])*np.linspace(0,1,22)[:,None],n,w) for C,n,w in Q]; fr=mv(fr,T); A=back+top+fr
    k.set_line_join(stick.cr.LINE_JOIN_ROUND)
    for q in A: shape(q,.016); k.set_source_rgb(*RGB(INK)); k.fill()
    k.save(); k.scale(.345,.215); k.arc(.02,1.72,1,0,2*pi); k.restore(); k.set_source_rgb(*(h*.72)); k.fill()
    def paint(q,b,ns,edge=.35):
        C,n,wd=q; shape(q); gr=stick.cr.LinearGradient(*C[0],*C[-1])
        for a,m in((0,.62),(.30,1.02),(.50,1.62),(.68,1.12),(1,.66)): gr.add_color_stop_rgb(a,*np.clip(h*m*b,0,1))
        k.set_source(gr); k.fill_preserve(); k.save(); k.clip()
        for i in range(ns):
            f=g.uniform(-.92,.92); a0=g.integers(0,7); a1=g.integers(15,22); Q=C+n*(wd*f)[:,None]; k.move_to(*Q[a0]); [k.line_to(*v) for v in Q[a0+1:a1]]; u=g.random(); p.ink(g.uniform(.0035,.0080),"2a130b" if u<.55 else "e0a878",.42 if u<.55 else .34)
        k.restore(); shape(q); p.ink(.0060,"2a130b",edge)
    for q in back: paint(q,.86,9)
    for q in top: paint(q,.98,10)
    for q in fr: k.save(); k.translate(.004,-.012); shape(q,.003); k.set_source_rgba(.10,.04,.02,.30); k.fill(); k.restore(); paint(q,1.10,11,.55)
    for a,b,c in(((-.30,.40),(-.38,.46),(-.41,.42)),((.27,.46),(.33,.54),(.38,.52)),((.03,.56),(.02,.63),(-.04,.65)),((-.385,.05),(-.42,.01),(-.43,-.05))): k.move_to(*a); k.curve_to(*a,*b,*c); p.ink(.010)
    k.save(); k.translate(P.turn*.02-.180,-.085); k.rotate(-.35); k.rectangle(-.058,-.022,.116,.044); k.set_source_rgb(*RGB("f7e3bd")); k.fill_preserve(); p.ink(.012); k.rectangle(-.018,-.022,.036,.044); k.set_source_rgb(*RGB("e2b878")); k.fill(); k.restore()
stick.EXTRAS["locks"]=("head",flow)
