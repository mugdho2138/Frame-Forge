from PIL import Image,ImageDraw,ImageFont; import textwrap
A=lambda s:ImageFont.truetype("fonts/Anton-Regular.ttf",s); D=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",s)
def board(fn,title,items,cols=2,w=780):
    h=w*16//9; th=190; m=36; rows=-(-len(items)//cols); I=Image.new("RGB",(m+cols*(w+m),130+rows*(h+th+m)),(18,21,29)); d=ImageDraw.Draw(I); d.text((m,28),title,font=A(62),fill=(240,236,226))
    for i,(f,n,t,c) in enumerate(items):
        x,y=m+(i%cols)*(w+m),130+(i//cols)*(h+th+m); I.paste(Image.open(f).convert("RGB").resize((w,h),Image.LANCZOS),(x,y)); d.text((x,y+h+8),n,font=A(34),fill=(224,64,44)); yy=y+h+56
        for l in textwrap.wrap(t,44)[:2]: d.text((x,yy),l,font=D(29),fill=(240,238,232)); yy+=37
        d.text((x,yy+2),c,font=D(24),fill=(150,163,184))
    I.save(fn,quality=93)
o=lambda n:f"out/s{n:02d}.png"
board("out/2-environment.jpg","ENVIRONMENT",[("out/env_ext.png","THE PRISON","Car park, fence, wall, towers, cell block","One connected place, same dusk in every shot"),("out/env_gate.png","THE GATE","Where he walks out, and where she walks in","Wet ground, razor wire, searchlights"),("out/env_cell.png","HIS CELL","Fourteen years, counted on the wall","Bunk, desk, books, caged lamp, moonlight"),("out/env_visit.png","VISITING ROOM","Numbered booths, glass, phones, steel stools","The whole second half happens here")])
B=[(1,"Just eleven minutes after leaving prison, this man broke back in.","Wide: whole prison behind him"),(2,"Because in the parking lot, he saw his wife.","He stops. She walks past to the gate"),(3,"And he'd just spent fourteen years in prison for killing her.","Close-up on his eyes"),(4,"The police found her blood all over his car,","Flashback: police lights, tape"),(5,"and a knife hidden under his bed.","Camera on the floor, under the bed"),(6,"They never found her body. But they had enough to put him behind bars.","Through the bars of his cell"),(7,"Now, the moment he saw her, he climbed back over the fence","Low angle, looking up"),
(8,"(same line, he goes over the top)","Level with the razor wire"),(9,"and followed her into the visiting room. She sat down across from another prisoner.","From the prisoner's side of the glass"),(10,"Kissed the glass.","Side view, both faces"),(11,"(short silence)","The prisoner, frozen. Her kiss on the glass"),(12,"And showed him a picture of their little girl.","The photo against the glass, Sable behind"),(13,"Confused, he walked over to a guard and asked what that man was in prison for.","The guard looks at his computer"),(14,"“He killed his wife.”","It hits him. She is looking at him. Cut")]
it=[(o(n),f"SHOT {n}",t,c) for n,t,c in B]
board("out/3-shots-1-to-6.jpg","SHOTS 1 TO 6",it[:6]); board("out/4-shots-7-to-14.jpg","SHOTS 7 TO 14",it[6:])
