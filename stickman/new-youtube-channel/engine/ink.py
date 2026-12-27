"""The first FrameForge stick people (stickman/stick.py), unchanged, standing in a studio3d world."""
import sys; sys.path.insert(0,__import__("os").environ.get("FRAMEFORGE") or __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"../../..")))
from stickman import stick
from stickman.stick import Pose,INK,extra,hold,_rgb as RGB
from math import pi,sin,cos
@extra("crew",on="body")
def crew(p,L,P):
    k=p.k; x=P.turn*.03
    p.oval(x-.085,.335,.040,.040); k.set_source_rgb(*RGB("f4b83f")); k.fill_preserve(); p.ink(.012); k.move_to(x-.085,.362); k.line_to(x-.066,.318); k.line_to(x-.104,.318); k.close_path(); k.set_source_rgb(*RGB("b8322a")); k.fill()
    k.rectangle(x+.045,.315,.09,.032); k.set_source_rgb(*RGB("f7f2e4")); k.fill_preserve(); p.ink(.009)
    k.rectangle(-.185,.015,.37,.050); k.set_source_rgb(*RGB("3a2a22")); k.fill(); k.rectangle(x-.032,.008,.064,.064); k.set_source_rgb(*RGB("e6b944")); k.fill_preserve(); p.ink(.010)
@hold("mag")
def mag(p,x,y,P):
    k=p.k; k.save(); k.translate(x,y+.05); k.rotate(.08); k.rectangle(-.13,-.09,.26,.21); k.set_source_rgb(*RGB("e0533d")); k.fill_preserve(); p.ink(.02); k.move_to(0,-.09); k.line_to(0,.12); p.ink(.012); k.rectangle(.025,.05,.08,.04); k.set_source_rgb(*RGB("fff3d0")); k.fill(); k.restore()
def _add(n,**r): stick.CAST[n]=stick.look(n,r)
_add("cole",skin="f6d0aa",style="messy",hair="c9782f",wear="shirt",top="2f59b8",trim="d9402f",shoes="2a2430",belly=1.0,extra=["crew"],scarf="")
_add("moss",skin="a8714c",style="curly",hair="2b2024",wear="shirt",top="2f59b8",trim="f2b632",shoes="2a2430",belly=1.18,beard="moustache",beard_color="2b2024",glasses="round",extra=["crew"],scarf="")
def ink(who,**pose):
    P=Pose(**pose); L=stick.CAST[who]
    def d(k):
        k.save(); k.scale(1,-1); k.set_line_cap(stick.cr.LINE_CAP_ROUND); k.set_line_join(stick.cr.LINE_JOIN_ROUND); p=stick.Pen.__new__(stick.Pen); p.k=k; stick.figure(p,L,P); k.restore()
    return d
