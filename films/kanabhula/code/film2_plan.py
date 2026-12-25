"""The shot plan of the second film (scenes 5 to 8), made from the real cameras and places of sheet2.py (film2_geo.json).
python film2_plan.py            the plan with its corrections -> film2_plan.json, and what the critic says
python film2_plan.py sheet      the sheet exactly as drawn, for comparison"""
import json, sys
from pathlib import Path
D=Path(__file__).resolve().parent; sys.path.insert(0,str(D.parents[2]))
from stickman.cinema import director as DR
G={g["id"]:g for g in json.load(open(D/"film2_geo.json",encoding="utf-8"))}
SAY=dict(a02="helper",a04="helper",a05="helper",a09="helper",a03="sajib",a06="sajib",b04="sajib",b07="sajib",c01="sajib",d01="kid",d03="kid",d02="dadi",d05="dadi",d04="dadi")
def plan(sheet=False):
    g={k:dict(v) for k,v in G.items()}; cut=0 if sheet else 1.6   # the first picture is shorter: the first line comes over it
    if not sheet:
        g["a01"]["d"]-=cut; g["b03"]["d"]+=.4; g["b04"]["d"]+=.6; g["c04"]["d"]-=.9; t=0
        for v in g.values(): v["t"]=round(t,2); t+=v["d"]
    T=lambda k:g[k]["t"]; E_=lambda k:round(g[k]["t"]+g[k]["d"],2); cam=lambda k,t:dict(t=round(t,2),eye=g[k]["eye"],at=g[k]["at"],fov=g[k]["fov"]); pos=lambda k,w="sajib":next(a for n,a,_ in g[k]["who"] if n.startswith(w))
    S=[]
    def shot(id,first,last,place,beats,sees,why,join="cut",join_why="",keys=None,**k):
        q=dict(id=id,beats=beats,place=place,sees=sees,why=why,join=join,join_why=join_why,camera=keys or [cam(first,T(first)+.01)],**k); q["from"],q["to"]=T(first),E_(last); S.append(q)
    def beside(*ks,end=None):
        """The camera walks level with him: one key at the beginning of every picture of the sheet."""
        if not sheet: far=ks[0]=="b07"; return [dict(t=T(ks[0]),beside="sajib",off=[.90,1.34,3.90] if far else [.49,1.34,3.25],aim=[1.0,1.02,0] if far else [.55,1.02,0],fov=41)]
        o=[cam(k,T(k)) for k in ks]
        return o+([dict(cam(end,T(end)-.05))] if end else [])
    shot("R1","a01","a01","road",["alone"],["sajib","helper"],"wide: one bus, one man, a whole night around them","start")
    shot("R2","a02","a06","road",["warned"],["sajib","helper"],"both faces stay in one picture, so the warning and the laugh answer each other","cut","he turns back to the voice at the door",[cam("a02",T("a02")),cam("a06",E_("a06"))],hold="a talk is one breath and is not cut")
    shot("R3","a07","a08","road",["alone2"],["sajib"],"the same place, now empty: the red lights take the last people away","cut","on the bus that starts",hold="the silence after the engine is the point",cue="the bus drives off")
    shot("F1","b01","b12","field",["blind"],["sajib"],"the camera walks beside him, as blind as he is","cut","on his first step down the bank",beside("b01","b12",end="b02"),cue="torch on, the bank of the road goes down",hold="the walk itself")
    shot("F2","b02","b02","field",["call"],["sajib"],"it stops when he stops: we listen with him","flow",keys=beside("b02"))
    shot("F3","b03","b03","field",["call"],["palms"],"his look becomes ours: where the voice is, nobody stands","flow",keys=[cam("b02",T("b03")),cam("b03",T("b03")+1.7)] if sheet else [dict(beside("b02")[0],t=T("b03")+.1),cam("b03",T("b03")+2.2)])
    shot("F4","b04","b04","field",["call"],["sajib"],"back to the face that wants to believe","cut" if sheet else "flow","on his answer",keys=[cam("b04",T("b04"))] if sheet else [cam("b03",T("b04")),dict(beside("b04")[0],t=T("b04")+1.7)],**({} if sheet else dict(later=dict(sajib=T("b04")+1.1))))
    shot("F5","b05","b05","field",["lured"],["sajib"],"from the place that calls: something looks at him","cut","on the call, to where it comes from")
    shot("F6","b06","b13","field",["lured"],["sajib"],"beside him again, he goes faster and the camera with him","cut","on his smile",beside("b06","b13",end="b07"),hold="his certainty grows step by step")
    shot("F7","b07","b07","field",["light"],["sajib"],"he runs, and the camera has to run","flow",keys=beside("b07",end="b08") if sheet else [dict(beside("b06")[0],t=T("b07")),dict(beside("b07")[0],t=T("b07")+1.5)])
    shot("F8","b08","b09","field",["light"],["sajib","flame"],"it stands still, only the light goes out","flow",keys=beside("b08") if sheet else beside("b07"),hold="the empty hand needs time")
    shot("F9","b10","b14","field",["thought"],["sajib"],"slower and slower: thinking stops the feet","flow",keys=[cam("b09",T("b10")),*beside("b10","b14")] if sheet else [dict(beside("b07")[0],t=T("b10")),dict(beside("b10")[0],t=T("b10")+3.0)])
    shot("F10","b15","b15","field",["thought"],["sajib"],"nothing moves but his eyes","flow",keys=[cam("b14",T("b15")),cam("b15",T("b15")+1.6)] if sheet else beside("b10"))
    shot("F11","b11","b11","field",["thought"],["sajib"],"now he flees and does not call it that","flow",keys=[cam("b15",T("b11")),cam("b11",E_("b11")-.05)] if sheet else beside("b10"))
    shot("M1","c01","c02","mud",["prints"],["sajib"],"high enough for the ground: the prints are the partner of this scene","cut","on the shoe that sinks in wet earth",[cam("c01",T("c01")),cam("c02",T("c02")+1.0)],cue="wet ground, the sound of the steps changes",hold="he follows them")
    shot("M2","c03","c03","mud",["double"],["prints"],"what he sees: one track has become two","cut","on his look down")
    shot("M3","c04","c04","mud",["double"],["shoe"],"the shoe goes into the print and fits: no word is needed","cut","on the foot that comes into the light")
    shot("M4","c05","c06","mud",["self"],["sajib"],"the face, still, until he understands","cut","on his breath",hold="understanding takes time")
    shot("D1","mix","d04","yard",["rule"],["dadi","kid"],"grandmother and child in one picture, the fire between them; the camera stands still, only the fire moves","match","the torch becomes the fire of the stove",[cam("d01",T("mix")),cam("d04",E_("d04"))] if sheet else [cam("d02",T("mix"))],cue="fire, the voice of a child",hold="a talk is one breath and is not cut")
    shot("E1","e01","e03","mud",["obey"],["sajib"],"exactly the picture he was left in: nothing may have moved","match","the fire becomes the torch again",[cam("e01",T("e01")),cam("e02",T("e03")),cam("e03",E_("e03")-.1)],cue="fire becomes torch, crickets",hold="he holds his breath, and so do we")
    shot("E2","e04","e04","mud",["behind"],["sajib"],"slowly past his shoulder into the dark that spoke","flow",keys=[cam("e03",T("e04")),cam("e04",E_("e04")-.2)])
    B=[("alone",0,E_("a01"),"","one man gets off a bus into fog","loneliness"),("warned",T("a02"),E_("a06"),"alone","the helper warns, he laughs","doubt"),("alone2",T("a07"),E_("a08"),"warned","the bus leaves, he lights the torch","being left"),("blind",T("b01"),E_("b12"),"alone2","he feels his way with one hand","lost"),("call",T("b02"),E_("b04"),"blind","he stops, looks to the voice, nobody is there","hope and fear"),("lured",T("b05"),E_("b13"),"call","he smiles and goes after it","worry for him"),("light",T("b07"),E_("b09"),"lured","he runs to a light, it goes out","shock"),("thought",T("b10"),E_("b11"),"light","he slows, stops, looks behind him","cold"),("prints",T("c01"),E_("c02"),"thought","fresh shoe prints, he follows","relief"),("double",T("c03"),E_("c04"),"prints","his own shoe fits the print","horror"),("self",T("c05"),E_("c06"),"double","he understands","shame"),("rule",T("mix"),E_("d04"),"self","grandmother tells the rule: do not walk","safety"),("obey",T("e01"),E_("e03"),"rule","he puts out the torch and stands still","held breath"),("behind",T("e04"),E_("e04"),"obey","dark fog moves behind him","dread")]
    ev=[]; add=lambda t,do,who="sajib",**k:ev.append(dict(t=round(t,2),do=do,who=who,**k)); go=lambda t0,t1,k,do="walk":add(t0,do,to=pos(k),dur=round(t1-t0,2))
    if sheet: add(T("a02"),"appear",place="road",at=pos("a02"))
    else: add(.2,"walk",to=pos("a01"),dur=1.0); add(E_("a01")-.8,"walk",to=pos("a02"),dur=.8,sound="steps")
    for k,w in SAY.items():
        add(T(k)+.1 if k!="a02" or sheet else 1.2,"say",w,dur=g[k]["d"]-.4)
        for o in [x for x in ("helper","sajib","dadi","kid") if x!=w and any(n==x for n,_,_ in g[k]["who"])]: sheet or add(T(k)+.7,"look",o,dur=.4)
    if sheet: add(T("a07"),"appear",place="road",at=pos("a07"))
    else: add(T("a07"),"walk",to=pos("a07"),dur=2.1)
    add(T("a07"),"exit","helper"); add(T("a08")+.4,"light",what=None) if sheet else add(T("a08")+.4,"light",sound="click")
    add(T("b01"),"appear",place="field",at=pos("b01")); go(T("b01"),T("b12"),"b12"); go(T("b12"),T("b02"),"b02"); add(T("b02")+.3,"look"); add(T("b03")+.2,"look",dur=.6); go(T("b04"),T("b04")+1.7,"b04"); 
    if sheet: add(T("b05"),"appear",place="field",at=pos("b05")); add(T("b06"),"appear",place="field",at=pos("b06"))
    else: add(T("b05"),"walk",to=pos("b05"),dur=1.5); add(T("b05")+1.5,"walk",to=pos("b06"),dur=2.1)
    add(T("b06")+.2,"smile"); go(T("b06")+.01,T("b13"),"b13"); go(T("b13"),T("b07"),"b07"); go(T("b07"),T("b08"),"b08","run"); add(T("b08")+.2,"look"); add(T("b09")+.5,"gasp"); 
    if sheet: go(T("b10"),T("b10")+1.8,"b10"); go(T("b14")-.5,T("b14"),"b14"); go(T("b15"),T("b15")+1,"b15"); go(T("b11"),E_("b11"),"b11")
    else: go(T("b10")-.6,T("b14"),"b14"); go(T("b11"),E_("b11"),"b11")
    add(T("b14")+.5,"look"); add(T("b15")+.9,"look",dur=.6)
    add(T("c01"),"appear",place="mud",at=pos("c01")); go(T("c02")+.5,E_("c02"),"c02")
    if sheet: add(T("c04"),"appear",place="mud",at=pos("c04")); add(T("c05"),"appear",place="mud",at=pos("c05"))
    else: add(T("c03"),"walk",to=pos("c04"),dur=g["c03"]["d"]-.2); add(T("c05")-1.0,"walk",to=pos("c05"),dur=1.0)
    add(T("c03")+.2,"look",dur=.5); add(T("c04")+.6,"step",what="shoe",sound="mud"); add(T("c05")+.4,"look"); add(T("c06")+.5,"gasp"); add(T("e01")+.8,"reach",what="torch"); add(T("e01")+1.5,"operate",what="torch",sound="click",**{"is":"off"}); add(T("e02")+.4,"hold breath"); add(T("e03")+.9,"look",dur=.6); add(T("e04")+.4,"hold breath")
    if not sheet: add(1.0,"look","helper")
    C=[]
    for k,v in g.items():
        if v["say"]: a=v["t"]+(.1 if k!="a02" or sheet else -1.2); C.append({"text":v["say"],"from":round(max(a,0),2),"to":round(v["t"]+v["d"]-.15,2)})
    P=lambda pl,at,**k:dict(place=pl,at=at,**k)
    d=dict(title="Kanabhula 2",aspect="16:9",style=dict(long=7.0,zooms=3),places=dict(road=dict(hour=.5,solids=dict(bus=[-1.8,.56,0,2.9,-11.8,.5])),field=dict(hour=.6),mud=dict(hour=1.5),yard=dict(hour=20)),
        people=dict(sajib=P("road",[1.45,.1,-2.3] if not sheet else pos("a01"),face=60),helper=P("road",pos("a02","helper"),face=60),dadi=P("yard",[-1.0,-.12,.42],tall=1.52,low=.72),kid=P("yard",[.98,-.14,.52],tall=1.25,low=.72)),
        props=dict(torch=dict(by="sajib",size=.2),palms=P("field",[-2.0,1.4,-5.2],size=2.4,moves=False),flame=P("field",[15.9,1.35,-2.2],size=.25,moves=False),prints=P("mud",[.35,.02,.1],size=1.0,moves=False),shoe=P("mud",[.2,.08,.17],size=.3,moves=False)),
        beats=[{"id":i,"from":a,"to":b,"because":w,"see":s,"feel":f} for i,a,b,w,s,f in B],events=sorted(ev,key=lambda e:e["t"]),shots=S,captions=C,
        question=dict(ask="Nobody knows he is coming: who calls him?",asked=round(1.2 if not sheet else T("a03"),2),answered=T("e03")),
        secrets=[dict(what="the prints are his own",words=["নিজেরই পিছু"],shown=T("c04")+1.6,thing="shoe")])
    d["sounds"]=[dict(t=e["t"],what=e["sound"]) for e in d["events"] if e.get("sound")]+([] if sheet else [dict(t=e["t"],what={"run":"running on dry stubble","gasp":"breath"}[e["do"]]) for e in d["events"] if e["do"] in("run","gasp")])
    return d
if __name__=="__main__":
    s=sys.argv[1:]==["sheet"]; d=plan(s); F=DR.check(d); print(DR.report(F)); print(len(F),"faults,",len(d["shots"]),"shots,",d["shots"][-1]["to"],"s")
    if not s: json.dump(d,open(D/"film2_plan.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
