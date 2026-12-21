"""Exercise the bundled scene at every cut without encoding a movie."""
from render import cuts, movie, Renderer, frame
import numpy as np

r = Renderer(144, 256)
samples = set()
for a,b in zip(cuts, cuts[1:]):
    assert frame(b) > frame(a)
    pixels = r.frame(movie((a+b)/2))
    assert len(pixels) == 144*256*3 and np.std(np.frombuffer(pixels, np.uint8)) > 2, a
    samples.add(pixels)
assert len(samples) == len(cuts)-1
print(f"{len(samples)} distinct shot previews passed")
