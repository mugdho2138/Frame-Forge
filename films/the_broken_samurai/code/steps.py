from onetake import *; from card import track; from layout_f import M as MF
A=[(11.6+.24*i) for i in range(6)]; B=[57.5,59.6,60.1,60.45,60.75,61.3]
W,H=640,360; o=Image.new('RGB',(3*W+80,4*H+2*110+130),'#101115'); d=ImageDraw.Draw(o); y=30
for name,sub,L in (('NEW WALK','Straight legs, big arm swing, heavy body. The foot on the ground does not slide.',A),('NEW DOOR','Slow start, faster, hits, small jump back. The master walks with it.',B)):
    d.text((20,y),name,font=MF(38),fill='white'); d.text((20,y+50),sub,font=MF(26),fill='#c9a25a'); y+=100
    for i,t in enumerate(L):
        s=film_at(t)
        if name=='NEW WALK': p,_=kgo(t)[0],0; c=KA+(KP-KA)*p; s.cam=(V(c[0]+4.6,1.25,c[2]+.3),V(c[0],1.22,c[2]),38,4.6)
        o.paste(shot(s,W,H),(20+(i%3)*(W+20),y+(i//3)*(H+15)))
    y+=2*(H+15)+15
o.save('out/New_Walk_And_Door.png')
