import sys,glob; from PIL import Image
L=sorted(f for p in sys.argv[2:] for f in glob.glob(f't_*_{p}.png')); n=int(sys.argv[1]); o=Image.new('RGB',(360*n,640*((len(L)+n-1)//n)))
for j,f in enumerate(L): o.paste(Image.open(f).resize((360,640)),(j%n*360,j//n*640))
o.save('s.jpg',quality=88); print(L)
