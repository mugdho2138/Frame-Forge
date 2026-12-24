"""Mouths of those who speak, read once from the recording, so that the film does not need it."""
import json, timing
v = timing.load(); out = {}
for who, a, b in (("proja", 64.5, 67.5), ("hero", 72.4, 73.1), ("widow", 80.55, 81.75)): out[who] = dict(at=a, lips=[v.lips(a + i / 30) for i in range(int((b - a) * 30))])
json.dump(out, open("lips.json", "w"))
