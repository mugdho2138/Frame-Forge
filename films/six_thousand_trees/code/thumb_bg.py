import film as M,numpy as np; from film import *; from stickman.render import ClipRenderer; from PIL import Image
st,kit=world("g"); R_=ClipRenderer(1080,1920,scale=1.5)
F=M.frame("g",st,kit,77.6); F.overlay=None; F.fade=0; F.past=None; F.prev=None
F.cam=((0,112,-60),(0,0,4.5),53.); F.items=[x for x in F.items if x[0] is kit["chair"]]; F.cards=[]
Image.frombytes("RGB",(1080,1920),R_.frame(F,st)).save("/tmp/bg.png")
q=P(turn=.0,mouth="o",eyes="wide",lift=1.,lids=0,brow=.5,prop="camera",hr=(.40,-.10),hl=(-.40,.34),nod=-.05,gaze=(.35,.8))
Image.fromarray(stick.draw(stick.CAST["andy"],q,1700)).save("/tmp/andy.png"); im=Image.open("/tmp/andy.png"); print(im.size,im.getbbox())
