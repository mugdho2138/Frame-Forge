"""The sheet of the changed shots: python fix_sheet.py, after fix.py."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"images"; F=Path(__file__).resolve().parents[3]/"stickman"/"fonts"
f=lambda z:ImageFont.truetype(str(F/"HindSiliguri-Bold-Bengali.ttf"),z,layout_engine=ImageFont.Layout.RAQM)
P=[("দৃশ্য ১. নৌকার পাশে",[("ear_wide","সজীব নৌকায় পিঠ ঠেকিয়ে বসে, দুই হাতে কান চেপে"),("fog_empty","গলা ডাকে, ক্যামেরা ডাকের দিকে ঘোরে। কেউ নেই"),("ear_close","চোখ সরছে, কিছু একটা সামনে দিয়ে যাচ্ছে")]),
("দৃশ্য ২. সজীবের এন্ট্রি",[("father_calls","বাবা ডাকছেন, তাই ক্যামেরা বাবার মুখে"),("son_hears","বাবার চোখ ধরে মাঠে সজীব, ডাক শুনে হাসে")]),
("দৃশ্য ৩. ঝগড়া",[("meal","একসাথে খেতে বসা। সজীব খায় না, পিঠের আড়ালে ব্যাগ"),("bag_seen","বাবা জগ নিয়ে উঠতেই ব্যাগটা দেখে ফেলেন"),("tells","“ঢাকায় একটা কাজ পাইছি, আব্বা। আজকেই যাইতেছি।”"),("father_asks","উঠানে। “ওইখানে পথ হারাইলে তোরে ডাকব কে?”"),("he_shouts","“আপনার ডাক আমার আর লাগব না!”"),("father_silent","বাবা চুপ, কাঁধের গামছা মুঠোয়")]),
("দৃশ্য ৬ আর ৯. ডাক আর দৌড়",[("caller_view","যে ডাকছে তার জায়গা থেকে সজীবকে দেখা"),("run_hope","আশার দৌড়: চোখ সামনে, হাত আলোর দিকে"),("run_fear","ভয়ের দৌড়: শরীর সামনে ঝোঁকা, চোখ পেছনে"),("run_fear2","ভয়ের দৌড়: পা এলোমেলো, হাত হাতড়াচ্ছে")])]
W,G,w=2000,40,940; h=w*9//16; pages=[]
for t,S in P:
    for k in range(0,len(S),6):
        q=S[k:k+6]; n=(len(q)+1)//2; im=Image.new("RGB",(W,130+n*(h+90)+20),"#14181f"); d=ImageDraw.Draw(im); d.text((G,36),t,font=f(52),fill="#f2e9d8")
        for i,(a,c) in enumerate(q): x=G+(i%2)*(w+G); y=130+(i//2)*(h+90); im.paste(Image.open(R/"fix"/f"{a}.jpg").resize((w,h),Image.LANCZOS),(x,y)); d.text((x+4,y+h+14),c,font=f(31),fill="#d8d2c4")
        pages.append(im)
o=R/"kanabhula-fixed-shots.pdf"; pages[0].save(o,save_all=True,append_images=pages[1:],resolution=110,quality=92)
for i,p in enumerate(pages): p.save(f"/tmp/fs{i}.jpg",quality=90)
print(o,len(pages))
