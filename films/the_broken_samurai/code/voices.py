"""Temporary voices. Download kokoro-v1.0.int8.onnx and voices-v1.0.bin from the kokoro-onnx releases on GitHub into this folder first."""
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro; from scipy.signal import resample, stft, istft
K=Kokoro('kokoro-v1.0.int8.onnx','voices-v1.0.bin'); SR=24000
def say(t,v,sp,st=0.,lang='en-us',whisper=0.):
    r=2**(st/12); x,_=K.create(t,voice=v,speed=sp/r,lang=lang); x=resample(x,int(len(x)/r))
    if whisper: f,tt,Z=stft(x,SR,nperseg=512); rng=np.random.default_rng(1); W=np.abs(Z)*np.exp(2j*np.pi*rng.random(Z.shape)); W[f<350]*=.15; y=istft(W,SR,nperseg=512)[1][:len(x)]; y=np.pad(y,(0,len(x)-len(y))); x=whisper*y*1.5+(1-whisper)*x
    return x/np.abs(x).max()
L=dict(n97=("Ninety-seven.",'am_puck',.72,-.5,'en-us',.8),stay=("Stay down... It's over.",'am_onyx',.82,-3.),n98=("Ninety-eight.",'am_puck',.72,-.5,'en-us',.7),n99=("Ninety-nine.",'am_puck',.72,-.5,'en-us',.55),dont=("Don't say it.",'am_onyx',.86,-2.),boy=("I can fix it, Master. I only need one night.",'af_sky',.86,2.6),genzo=("Broken things have no place here.",'bm_george',.84,-1.5,'en-gb'),nar=("My master told me this story only once. It began with a boy, at a closed gate.",'bf_emma',.92,0,'en-gb'),nar2=("Nobody saw that boy again.",'bf_emma',.88,0,'en-gb'),
 g1=("Don't look. It's broken.",'af_sky',.86,3.4),g2=("Can you fix it?",'af_sky',.86,3.4),m1=("Count to a hundred, and a broken thing wakes up.",'am_michael',.86,-1),m2=("But people get scared. They always stop at ninety-nine.",'am_michael',.88,-1),m3=("I will tell you about a boy who did not stop.",'am_michael',.90,-1))
for k,a in L.items(): x=say(*a); sf.write(f'../voices/{k}.wav',x,SR); print(k,round(len(x)/SR,2))
