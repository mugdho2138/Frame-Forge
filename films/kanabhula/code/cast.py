"""The people of Kanabhula. Winter 1996, Chalan Beel."""
import sys; from pathlib import Path as _P; sys.path.insert(0,str(_P(__file__).resolve().parents[3]))
from dataclasses import replace
from stickman.cinema import rig
from stickman.cinema.rig import Who, Look
LK=lambda **a:replace(Look(low="none",scarf="",low_color="ffffff"),**a)
SKN="d79c6c"
CAST=dict(
 sajib=Who(LK(name="sajib",skin=SKN,hair="241b1a",belly=.92,size=1.0),top="3e6b58",legs="4a4f5c",feet="shoe",shoe="8a6a4a",hair="sajib",neck="knit",bag=True),
 sajib_home=Who(LK(name="sajib",skin=SKN,hair="241b1a",belly=.92),top="7f9bb0",legs="5b5348",feet="shoe",shoe="8a6a4a",hair="sajib",neck="shirt",sleeve="half",bag=True),
 sajib_dawn=Who(LK(name="sajib",skin=SKN,hair="241b1a",belly=.92),top="3e6b58",legs="4a4f5c",feet="shoe",shoe="8a6a4a",hair="sajib",neck="knit",shawl=True,mud=1.0,cold=.35),
 baba=Who(LK(name="baba",skin="c98c5e",hair="6f6863",beard="moustache",beard_color="8d8680",belly=.98,size=.985,low_color="3f6478",low_line="e6d3a4"),top="e9e4d6",low="lungi",hair="baba",neck="genji",sleeve="none",age=.75),
 baba_dawn=Who(LK(name="baba",skin="c98c5e",hair="6f6863",beard="moustache",beard_color="8d8680",belly=.98,size=.985,low_color="3f6478",low_line="e6d3a4"),top="e9e4d6",low="lungi",hair="baba",neck="genji",sleeve="none",age=.95,shawl=True,mud=1.0,cold=1.0),
 dadi=Who(LK(name="dadi",skin="c9936a",hair="a8a29a",belly=.92,size=.86,low_color="b99a78",trim="6e2530",glasses="round",lips="b5483c"),top="6e2530",low="saree",hair="dadi",neck="saree",sleeve="half",age=1.0,wrap="4d5a45"),
 kid=Who(LK(name="kid",skin=SKN,hair="241b1a",belly=.94,size=.70,trim="d9a441"),top="35597a",legs="s6b5a48",hair="monkey",neck="kidknit",cold=.15),
 helper=Who(LK(name="helper",skin="b57b50",hair="1d1716",beard="moustache",beard_color="1d1716",belly=.96,size=1.02),top="6d6a4e",legs="39465e",feet="shoe",shoe="4a3a30",hair="muffler",neck="jacket"),
)

rig.PEOPLE.update(CAST)

# ---- the first minute: the afternoon of the game, and the night at the boat
from stickman.cinema.rig import Who as _W
_s=CAST["sajib_home"]; _S=replace(_s,top="6f8f5a",bag=False,feet="bare")
CAST.update(
 sajib_play=_S, sajib_blind=replace(_S,blind=0.0), sajib_tie=replace(_S,blind=.135,held=True), sajib_untie=replace(_S,blind=.120),
 baba_blue=replace(CAST["baba"],top="2f66ad",neck="shirt",sleeve="half"),
 # his friends are nineteen as well: his height, long lungi or trousers, the first moustache and stubble
 rafiq=Who(LK(name="rafiq",skin="b57b50",hair="1d1716",belly=.96,size=1.02,beard="thin",beard_color="2a1c18",low_color="6b2f3a",low_line="e3c79a"),top="efe9da",low="lungi",hair="baba",neck="genji",sleeve="none"),
 milon=Who(LK(name="milon",skin="c68a5c",hair="2a1c18",belly=.96,size=1.01,style="curly",beard="stubble",beard_color="4a3026"),top="c98f35",low="lungi",neck="shirt",sleeve="half"),
 tota=Who(LK(name="tota",skin="a86f47",hair="191413",belly=.92,size=1.0,style="short",beard="stubble",beard_color="3a2620"),top="a8503f",legs="55606a",neck="shirt",sleeve="half"),
)
CAST["milon"]=replace(CAST["milon"],look=replace(CAST["milon"].look,low_color="31506b",low_line="d8dfe4"))
rig.PEOPLE.update(CAST)
