"""Script lines on the voice: speech-recognition letter times give every word its real place."""
import json, unicodedata, difflib, sys
from pathlib import Path
import numpy as np
from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from stickman.voice import Voice, sounds
H=Path(__file__).parent
LINES=["ঠক! ঠক! ঠক!","দরজার ওপাশে কে, সেটা জানলে চোরটা জীবনেও ফোন দিত না!","চল্লিশ মিনিট আগে…","চোরটার খাতায় ছিল পাঁচটা নাম।","রাকিব, নুসরাত, তানভীর, মিম… আর সাদিয়া।","ব্যাংকের অফিসার সেজে সে প্রথম ফোন দিল রাকিবকে।","\"স্যার, আপনার অ্যাকাউন্ট হ্যাক হয়েছে! কোডটা বলেন!\"","রাকিব কোড তো দিলই, সাথে পিনও দিয়ে দিল।",
"নুসরাত বলল,","\"দাঁড়ান, আগে ফেসবুকে একটা পোস্ট দেই।\"","তানভীর বলল,","\"ভাই, অ্যাকাউন্টে তেরো টাকা আছে। পারলে আপনি কিছু পাঠান।\"","মিম তো ঘুম থেকেই উঠল না।","এবার সাদিয়া।","\"ম্যাডাম, কোডটা বলেন।\"","\"লেখেন… এক।\"","\"তারপর?\"","\"একটু ধরেন, তরকারি পুড়ে যাচ্ছে।\"",
"চল্লিশ মিনিট গেল।","চোর ঘামছে, কিন্তু লোভে ফোন রাখে না।","\"ম্যাডাম… শেষ সংখ্যাটা?\"","সাদিয়া শান্ত গলায় বলল,","\"শেষ সংখ্যাটা… আপনার দরজায়।\"","ঠক! ঠক! ঠক!","দরজা খুলতেই পুলিশ!","সামনে সাদিয়া নিজে, সাইবার পুলিশের ইন্সপেক্টর।","তরকারি পোড়েনি।","পুড়েছে চোরের কপাল।","মনে রাখবেন, ব্যাংক কখনো ফোনে কোড বা পিন চায় না।","এবার বলেন, আপনার কোন বন্ধুটা রাকিব?","ট্যাগ করেন!"]
N=lambda s:unicodedata.normalize("NFD",s)
ok=lambda c:unicodedata.category(c)[0] in "LM"
def load():
    v=Voice(H/"voice.wav",LINES)
    heard=[(t,c) for t,k in json.loads((H/"asr.json").read_text()) for c in N(k) if ok(c)]
    toks=[(w,i) for i,l in enumerate(LINES) for w in l.split() if any(ok(c) for c in w)]
    ch=[(k,c) for k,(w,_) in enumerate(toks) for c in N(w) if ok(c)]
    m=difflib.SequenceMatcher(None,[c for _,c in ch],[c for _,c in heard],autojunk=False)
    T=np.full(len(ch),np.nan)
    for a,b,n in m.get_matching_blocks():
        for q in range(n):
            if n>=2: T[a+q]=heard[b+q][0]
    # fill gaps by sound length, keep the order
    g=np.flatnonzero(~np.isnan(T)); T=np.interp(np.arange(len(ch)),g,T[g]); T=np.maximum.accumulate(T)
    first=[next(i for i,(k,_) in enumerate(ch) if k==j) for j in range(len(toks))]
    on=v.on
    st=[]
    for j,f in enumerate(first):
        t=T[f]-0.05; i=int(np.clip(t*100,0,len(on)-1))
        if not on[i]:  # nearest beginning of sound
            q=np.flatnonzero(on[i:i+45]); t=(i+q[0])/100 if len(q) else t
        else:
            k=i
            while k>max(0,i-18) and on[k-1]: k-=1
            if k>max(0,i-18): t=k/100  # a pause just before: start with the sound
        i=int(t*100); z=on[i:i+45]  # a scrap of the word before, then a pause: the word begins after it
        o=np.flatnonzero(~z)
        if len(o) and o[0]<9:
            q=np.flatnonzero(z[o[0]:])
            if len(q) and q[0]>=12: t=(i+o[0]+q[0])/100
        st.append(t)
    st=np.maximum.accumulate(np.array(st)); words=[];moves=[]
    for j,(w,i) in enumerate(toks):
        a=st[j]; b=st[j+1] if j+1<len(toks) else v.length
        b=max(b,a+.06); seg=np.flatnonzero(on[int(a*100):int(b*100)]); e=a+(seg[-1]+1)/100 if len(seg) else b
        # the first long pause ends the word
        z=on[int(a*100):int(e*100)]; r=0
        for q,x in enumerate(z):
            r=0 if x else r+1
            if r>=22 and q>25: e=a+(q-r+1)/100;break
        if w.startswith("ইন্সপেক্টর"): e=min(e,a+.72)
        words.append((round(a,3),round(e,3),w,i)); q_=sounds(w); c=np.concatenate([[0],np.cumsum([y for _,y in q_])]); c=a+c/c[-1]*(e-a)
        moves+=[(c[r],max(c[r+1],c[r]+.01),q_[r][0]) for r in range(len(q_))]
    v.words,v.moves=words,moves; v.starts=np.array([x[0] for x in moves])
    v.lines=[(min(w[0] for w in words if w[3]==i),max(w[1] for w in words if w[3]==i)) for i in range(len(LINES))]
    return v
if __name__=="__main__":
    v=load()
    for i,(a,b) in enumerate(v.lines): print(i,round(a,2),round(b,2),"|"," ".join(f"{w[2]}@{w[0]:.2f}" for w in v.words if w[3]==i))
    print(v.length)
