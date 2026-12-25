"""The one render sheet of the whole film, in the order of the story: python all_sheet.py"""
import ast, re, textwrap; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
H=Path(__file__).resolve(); R=H.parents[1]/"images"; F=H.parents[3]/"stickman"/"fonts"/"HindSiliguri-Bold-Bengali.ttf"; f=lambda z:ImageFont.truetype(str(F),z,layout_engine=ImageFont.Layout.RAQM)
import sys; sys.path.insert(0,str(H.parents[3])); from stickman.lettering import letters
def put(im,x,y,t,z,c): m=letters(t,z,True); m=m if m.width<=940 else m.resize((940,int(m.height*940/m.width))); im.paste(Image.new('RGB',m.size,c),(x,y),m)
S=next(ast.literal_eval(n.value) for n in ast.parse((H.parent/"rest_sheet.py").read_text()).body if isinstance(n,ast.Assign) and n.targets[0].id=="S")
X=dict(ear_wide="গলাটা: “সজীব... বাড়ি চল, বাপ।”",fog_empty="ক্যামেরা ডাকের দিকে ঘোরে। কেউ নেই",ear_close="সজীব: “তুমি আমার বাবা না।” কিছু একটা সামনে দিয়ে যাচ্ছে",father_calls="বাবা: “ও সজীব! ভাত জুড়ায়া যায়। এইদিকে আয়, বাপ।”",son_hears="ডাক শুনে সজীব হাসে, গলাটার দিকে হাঁটে",meal="একসাথে খেতে বসা। সজীব খায় না, পিঠের আড়ালে ব্যাগ",bag_seen="বাবা জগ নিয়ে উঠতেই ব্যাগটা দেখে ফেলেন",tells="সজীব: “ঢাকায় একটা কাজ পাইছি, আব্বা। আজকেই যাইতেছি।”",father_asks="উঠানে। বাবা: “ওইখানে পথ হারাইলে তোরে ডাকব কে?”",he_shouts="সজীব: “আপনার ডাক আমার আর লাগব না!”",father_silent="বাবা চুপ, কাঁধের গামছা মুঠোয়",plates_left="দুটো থালা, মাছের টুকরাটা পড়ে আছে",void6="ক্যামেরা ডাকের দিকে। আলো কুয়াশায় থেমে গেছে, কেউ নেই",caller_view="যে ডাকছে তার জায়গা থেকে দেখা",run_hope="আশার দৌড়: “আব্বা! আমি এইখানে!”",void8="কানের পেছনে তাকালে শুধু অন্ধকার",run_fear="ভয়ের দৌড়: শরীর সামনে ঝোঁকা, চোখ পেছনে",run_fear2="পা পিছলায়, হাত সামনে হাতড়ায়",run_father="বাবাকে দেখে ছুটে যাওয়া: “আব্বা!”",void14="বড় সজীবের চোখে মাঠ: শুধু নীল কুয়াশা")
Q=[("১. নৌকার পাশে","ear_wide fog_empty ear_close"),("২. সজীবের এন্ট্রি","father_calls son_hears"),("৩. ঝগড়া","meal bag_seen tells father_asks he_shouts father_silent plates_left 22"),("৪. ছয় মাস","23 24 25 26"),("৫. ফাঁকা রাস্তা","27 28 29 30 31"),("৬. বাবার গলা","32 33 void6 caller_view 34 run_hope 36 37"),("৭. পায়ের ছাপ","38 39 40"),("৮. দাদির কথা","41 42 43 44 45 void8"),("৯. বিলের কিনারা","run_fear run_fear2 46 47 48 49 50 51"),("১০. ভোর","52 run_father 54 55 56"),("১১. বাবা যা শুনেছিলেন","57 58 59 60 61 62 63 64"),("১২. মাঠের দাগ","65 66 67 68 69"),("১৩. বাড়ি ফেরা","70 71 72 73"),("১৪. তিরিশ বছর পর","74 75 void14 76")]
W,G,w=2000,40,940; h=w*9//16; P=[]; no=0
for t,q in Q:
    q=q.split()
    for k in range(0,len(q),6):
        g=q[k:k+6]; im=Image.new("RGB",(W,125+(len(g)+1)//2*(h+125)),"#14181f"); d=ImageDraw.Draw(im); put(im,G,36,t,46,"#f2e9d8")
        for i,a in enumerate(g):
            no+=1; x=G+i%2*(w+G); y=125+i//2*(h+125); im.paste(Image.open(R/("rest" if a.isdigit() else "fix")/f"{a}.jpg").resize((w,h),Image.LANCZOS),(x,y)); c=X.get(a) or " ".join(z for z in S[int(a)][1:3] if "কোনো কথা" not in z); ls=textwrap.wrap(f"{no}. {c}",66); [put(im,x+4,y+h+14+j*42,l+("..." if j==1 and len(ls)>2 else ""),27,"#d8d2c4") for j,l in enumerate(ls[:2])]
        P.append(im)
P[2].resize((700,int(700*P[2].height/2000))).save("/tmp/pg.jpg"); P[0].save(R/"kanabhula-sheet.pdf",save_all=True,append_images=P[1:],resolution=110,quality=88); print("pages",len(P),"shots",no)
