"""Words of the sheets, with every Bangla sign."""
from PIL import Image; from stickman.lettering import letters
def put(im,x,y,t,z,c): m=letters(t,z,True); m=m if m.width<=940 else m.resize((940,int(m.height*940/m.width))); im.paste(Image.new("RGB",m.size,c),(x,y),m)
