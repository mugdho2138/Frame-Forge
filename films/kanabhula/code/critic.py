"""The critic of the bodies: python critic.py. Builds every shot without rendering it and holds each arm against what people can do.
wrist: bent at most 60 degrees (at rest under 38, which rig.wrist() now enforces); elbow: 0 to 145, never backwards; bones: never stretched."""
import sys, fix, rest, opening as OPN; from fix import *
OPN.Q=.25; want=sys.argv[1:]; ALL={**{f"r{k}":v for k,v in rest.SHOTS.items()},**F_}; bad=0
for n,f in ALL.items():
    if want and n not in want: continue
    for c in(rig.draw_skel,rig.draw,rig.huddle,rig.crossed): c.cache_clear()
    rig.ARMS.clear()
    try: f()
    except Exception as x: print(n,"ERROR",str(x)[:120],flush=True); KEEP.clear(); continue
    w=[]
    for a in rig.ARMS:
        if abs(a["wrist"])>60: w.append(f"wrist {a['wrist']:.0f}")
        if abs(a["elbow"])>145: w.append(f"elbow {a['elbow']:.0f}")
        if abs(a["turn"])>.45 and a["elbow"]*(1 if a["turn"]>0 else -1)<-12: w.append(f"elbow backwards {a['elbow']:.0f}")
        if a["up"]>rig.UP*1.04 or a["fore"]>rig.FORE*1.04: w.append(f"bone {a['up']:.2f}/{a['fore']:.2f}")
    if w: bad+=1; print(n,"; ".join(dict.fromkeys(w)),flush=True)
print("shots with a fault:",bad,"of",len(ALL if not want else want))
