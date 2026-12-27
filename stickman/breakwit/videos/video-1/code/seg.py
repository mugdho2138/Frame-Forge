import sys,os,subprocess; A,B,OUTF=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; sys.argv=["join.py","/tmp/F","x.mp4"]; exec(open("join.py").read().split('if __name__')[0])
p=subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -f mpegts {OUTF}".split(),stdin=subprocess.PIPE)
for f in range(A,B): u=np.ascontiguousarray(get(f)[...,::-1]); caption(u,f/FPS); p.stdin.write(u.tobytes())
p.stdin.close(); p.wait(); print("ok",A,B)
