import json,sys
from pathlib import Path
F="from"
plan=dict(title="Late",aspect="16:9",language="en",question=dict(ask="Who calls at midnight?",asked=1.2,answered=9.5),
 places=dict(flat=dict(hour=23,solids=dict(wall=[-4,4,0,3,-1.6,-1.45])),street=dict(hour=23,solids={})),
 people=dict(nila=dict(place="flat",at=[.35,0,-.6],face=120,tall=1.62,low=.80,mood="tired"),tom=dict(place="street",at=[2.6,0,-.4],face=180,tall=1.78)),
 props=dict(phone=dict(place="flat",at=[-.30,.76,-.45],size=.14)),
 beats=[{"id":"ring",F:0,"to":4.2,"place":"flat","on":["nila","phone"],"for":"act","see":"a phone lights up, she reaches for it","feel":"unease"},
  {"id":"listen",F:4.2,"to":7.4,"because":"ring","place":"flat","on":["nila"],"for":"learn","see":"her face changes while she listens","feel":"dread","cut":"on the phone at her ear"},
  {"id":"run",F:7.4,"to":11.4,"because":"listen","place":"street","on":["tom"],"for":"go","see":"a man runs through the night","feel":"hurry","cue":"dark street, running steps"}],
 events=[dict(t=.2,do="look",who="nila",at_what="phone",mood="wonder"),dict(t=.9,do="reach",who="nila",what="phone",dur=.7),dict(t=1.6,do="grasp",who="nila",what="phone"),dict(t=1.9,do="lift",who="nila",what="phone",to="ear"),dict(t=3.0,do="say",who="nila",text="Hello?",dur=.7,at_what=[2,1.4,2]),
  dict(t=5.0,do="react",who="nila",mood="fear",at_what=[2,1.3,1]),dict(t=7.5,do="run",who="tom",to=[-3.0,0,-.4],dur=1.9,sound="running"),dict(t=9.8,do="gasp",who="tom",sound="breath",at_what="left")],
 captions=[{F:3.0,"to":4.0,"text":"Hello?"},{F:5.2,"to":7.2,"text":"I am outside. Do not open the door."}],
 sounds=[dict(t=7.5,what="running"),dict(t=9.8,what="breath")])
sys.path[:0]=[str(p) for p in Path(__file__).resolve().parents]
from stickman.cinema import director
plan,done,left=director.fix(director.draft(plan)); Path(__file__).with_name("plan.json").write_text(json.dumps(plan,indent=1))
print(*(q["shot"]+" "+q["kind"]+" -> "+q["did"] for q in done),director.report(left),sep="\n")
