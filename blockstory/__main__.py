"""python -m blockstory look|preview|film MODULE [options]"""
import argparse,importlib,subprocess,sys,time
from pathlib import Path
from PIL import Image
from blockstory import kit
a=argparse.ArgumentParser(prog='blockstory');a.add_argument('do',choices=['look','preview','film']);a.add_argument('module',help='for example blockstory.lantern_town')
a.add_argument('--engine',choices=['ff','cpp'],default='ff');a.add_argument('--size',help='WIDTHxHEIGHT');a.add_argument('--fps',type=int);a.add_argument('--samples',type=int,default=24,help='cpp only')
a.add_argument('--times',type=float,nargs='*',help='look: seconds to show');a.add_argument('--voice',help='sound file to lay under the picture');a.add_argument('--out');o=a.parse_args()
sys.path.insert(0,'.');F=importlib.import_module(o.module);E=importlib.import_module('blockstory.'+o.engine)
W,H=map(int,(o.size or dict(look='360x640',preview='360x640',film='1080x1920')[o.do]).split('x'));fps=o.fps or (12 if o.do=='preview' else 24)
out=Path(o.out or f"blockstory/out/{o.module.split('.')[-1]}-{o.do}.{'jpg' if o.do=='look' else 'mp4'}");out.parent.mkdir(parents=True,exist_ok=True)
def pic(t,i): return kit.caption(Image.fromarray(E.render(kit.at(F,t),W,H,o.samples,i)),t,F)
b=time.time()
if o.do=='look':
    T=o.times or [c+(d-c)*k for c,d in zip(F.CUTS,F.CUTS[1:]) for k in(.02,.5,.95)];n=min(6,len(T));im=Image.new('RGB',(W*n,H*((len(T)+n-1)//n)))
    for i,t in enumerate(T):im.paste(pic(t,i),(i%n*W,i//n*H))
    im.save(out,quality=92)
else:
    n=round(F.DUR*fps);snd=['-i',o.voice,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k'] if o.voice else []
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',*snd,'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(pic(i/fps,i).tobytes())
        if i%max(1,n//10)==0:print(f'{i}/{n} frames, {time.time()-b:.0f} s',flush=True)
    p.stdin.close()
    if p.wait():sys.exit('ffmpeg failed')
print(f'{out}  {time.time()-b:.0f} s')
