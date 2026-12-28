from cast import *; from PIL import Image,ImageDraw,ImageFont
F=lambda n,s:ImageFont.truetype({"a":"fonts/Anton-Regular.ttf","b":"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"}[n],s)
W=2160; rows=[]
def bg(h):
    y,x=np.mgrid[0:h,0:W].astype("f4"); g=.20+.14*np.exp(-((x-W*.6)/900)**2-((y-h*.45)/420)**2); return np.dstack((g*.92,g,g*1.13))
def put(B,im,cx,by,an):
    H,Wd=im.shape[:2]; x0=int(cx-an[0]); y0=int(by-an[1]); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(B.shape[1],x0+Wd),min(B.shape[0],y0+H); s=im[Y0-y0:Y1-y0,X0-x0:X1-x0]; a=s[...,3:]; B[Y0:Y1,X0:X1]=B[Y0:Y1,X0:X1]*(1-a)+s[...,:3]*a
def row(who,name,role,views,faces,h=760):
    B=bg(h); base=h-60
    for i,p in enumerate(views):
        cx=470+i*285; y,x=np.mgrid[0:h,0:W].astype("f4"); sh=np.exp(-((x-cx)/85)**2-((y-base-4)/13)**2)*.6; B*=(1-sh)[...,None]
        im,_,an,_=make(who,p,1.12 if who!="girl" else 1.12); put(B,im,cx,base,an)
    for i,(p,lab) in enumerate(faces):
        im,_,an,J=make(who,p,2.15); hx,hy=J["head"]; cx,cy=1500+(i%2)*330,205+(i//2)*335; s=im[int(hy-150):int(hy+150),int(hx-150):int(hx+150)]; T=np.zeros((300,300,3),"f4")+np.array((.42,.47,.55)); 
        a=s[...,3:]; T=T*(1-a)+s[...,:3]*a; m=np.zeros((300,300),"f4"); cv2.rectangle(m,(6,6),(293,293),1,-1); y0,x0=int(cy-150),int(cx-150); B[y0:y0+300,x0:x0+300]=B[y0:y0+300,x0:x0+300]*(1-m[...,None])+T*m[...,None]
    I=Image.fromarray((B.clip(0,1)*255).astype("u1")); d=ImageDraw.Draw(I); d.text((60,78),name,font=F("a",74 if len(name)<10 else 50),fill=(240,236,226)); 
    for i,l in enumerate(role.split("|")): d.text((62,180+i*38),l,font=F("b",24),fill=(190,200,214))
    for i,(p,lab) in enumerate(faces): d.text((1500+(i%2)*330-138,205+(i//2)*335+150),lab,font=F("b",21),fill=(205,212,224))
    d.line((40,h-3,W-40,h-3),fill=(70,80,98),width=3); return np.asarray(I)
P=Pose; S=POSES["standing"]
rows.append(row("sable","SABLE","Main character|Approved design,|unchanged",[P(),P(view=38,head=(-22,6,0),face="serious"),P(view=68,face="cold")],[(P(face="calm"),"just freed"),(P(view=20,face="shocked"),"sees her"),(P(view=30,face="determined"),"goes back in"),(P(face="confused"),"asks the guard")]))
rows.append(row("wife","THE WIFE","Supposed to be dead|Long dark hair, teal coat,|gold buckle, red lips",[P(mouth="smile",face="smug"),P(view=38,face="calm",mouth="smile",rw=(.17,1.02,.06),re=(1,0,-.2)),P(view=68,face="calm",mouth="flat")],[(P(face="calm",mouth="flat"),"calm"),(P(face="smug",mouth="smile"),"cold smile"),(P(view=68,face="proud",mouth="kiss"),"the kiss"),(P(view=-25,face="devious",mouth="smile"),"she knows")]))
rows.append(row("inmate","PRISONER 40817","Her next husband|Faded blues, number patch,|stubble, no sleep",[P(face="tired"),P(view=-38,face="sad"),P(view=-68,face="tired")],[(P(face="tired"),"worn out"),(P(face="shocked"),"sees her alive"),(P(view=-25,face="terrified"),"frozen"),(P(face="crying"),"the photo")]))
rows.append(row("guard","THE GUARD","Has seen everything|Navy uniform, cap, badge,|belt, radio, keys",[P(face="serious"),P(view=-38,face="cold",lw=(-.18,1.02,.03),le=(-1,.1,-.2),lh="fist"),P(view=-68,face="cold")],[(P(face="cold"),"bored"),(P(face="serious",head=(0,28,0)),"reads the screen"),(P(view=25,face="serious",mouth="e"),"\u201cHe killed his wife.\u201d"),(P(view=-30,face="suspicious"),"suspicious")]))
Image.fromarray(np.vstack(rows)).save("out/1-characters.png")
