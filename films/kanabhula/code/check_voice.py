"""What a listener's ear (Whisper) hears in every voice line: python check_voice.py"""
import subprocess, numpy as np, json
from pathlib import Path
from faster_whisper import WhisperModel
V=Path(__file__).resolve().parents[1]/"voices"; m=WhisperModel("large-v3",device="cuda",compute_type="int8"); J=json.load(open(V/"lips.json"))
for i,l in enumerate(J):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(V/f"{i:02d}.wav"),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,"<f4"); print(i,l["text"],"=>"," ".join(s.text for s in m.transcribe(x,language="bn",beam_size=5)[0]),flush=True)
