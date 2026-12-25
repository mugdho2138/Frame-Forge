from stickman.cinema.kit import *
M=Movie(__file__,globals())
M.cast(nila=Who(Look(name="nila",skin="d79c6c",hair="2a1c18",style="long",lashes=True,low="none",scarf=""),top="7a4a78",legs="35425f",feet="bare",neck="knit"),tom=Who(Look(name="tom",skin="c68a5c",hair="241b1a",low="none",scarf="",beard="stubble",beard_color="2a1c18"),top="4d5a45",legs="3a3f4c",feet="shoe",hair="sajib",neck="jacket"))
@M.set("flat",inside=True)
def flat(s):
    s.box((0,-.05,3),(9,.1,10),hexc("b99a7a"),WOOD); s.box((0,1.9,-1.5),(9,3.9,.1),hexc("8a94a5"),CLAY); s.box((.35,.17,-.62),(.42,.34,.40),hexc("9a4a3a"),PLAIN)
    s.box((-.42,.70,-.45),(.6,.04,.5),hexc("c08a58"),WOOD); s.tube([(-.42,0,-.45),(-.42,.70,-.45)],.03,hexc("555555"),TIN,12)
@M.set("street")
def street(s):
    s.box((0,-.05,0),(40,.1,40),hexc("5a5a58"),TAR); [s.box((x*2.4,1.6,-3),(2.3,3.2,.6),hexc(c),CLAY) for x,c in zip(range(-4,5),("8a6f5a","6f7a80","94806a","7a6a78")*3)]
    for x in(-3,2): s.tube([(x,0,-1.6),(x,3.2,-1.6)],.05,hexc("444444"),TIN,12)
@M.thing("phone")
def phone(s): s.box((0,0,0),(.07,.14,.012),hexc("20242c"),PLAIN); s.box((0,0,.008),(.06,.12,.004),(.8,1.0,1.3),GLOW,tr=1.0)
M.ready()
