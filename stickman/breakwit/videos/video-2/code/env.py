from sets import *; import sys
k=float(sys.argv[2]); spp=int(sys.argv[3])
def ext(): start(); exterior((-45,45)); sky(.24); shoot("out/env_ext.png",(16,-40,25),(0,22,7),30,k=k,spp=spp,expo=.75)
def gate(): start(); exterior((-24,24),beam=(8,-6,0)); sky(.24); shoot("out/env_gate.png",(-3.2,-16,1.6),(.6,4,5.4),25,k=k,spp=spp,expo=.75)
def cel(): start(); cell(); dark((.3,.4,.6),.10); shoot("out/env_cell.png",(.62,-.62,1.55),(-.12,2.3,1.22),20,k=k,spp=spp,expo=.6)
def vis(): start(); visiting(); desk(); dark((.5,.6,.7),.06); shoot("out/env_visit.png",(-3.6,-5.6,1.9),(-.5,0,1.25),23,k=k,spp=spp,expo=.35)
for n in sys.argv[1].split(","): dict(ext=ext,gate=gate,cell=cel,visit=vis)[n]()
