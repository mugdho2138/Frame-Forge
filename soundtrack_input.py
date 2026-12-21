"""Local inputs for the 66-second harbor demo."""
from pathlib import Path
import json
import numpy as np
from scipy.io.wavfile import read


def dialogue():
    rate = 24000
    output = np.zeros(rate * 66, dtype=np.int16)
    if Path("dialogue.wav").exists():
        hz, data = read("dialogue.wav")
        if hz != rate or data.ndim != 1 or data.dtype != output.dtype or len(data) > len(output):
            raise ValueError("Use 24 kHz mono signed 16-bit PCM WAV up to 66 seconds.")
        output[:len(data)] = data
    return rate, output


def timings():
    path = Path("words.json")
    rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    end = 0
    for start, stop, word, speaker in rows:
        if not (end <= start < stop <= 66 and len(word.split()) == 1):
            raise ValueError(f"Invalid caption at {start}: {word}")
        end = stop
    return rows
