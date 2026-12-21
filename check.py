"""Exercise the bundled scene at every cut without encoding a movie."""

from render import cuts, movie, Renderer, frame
import numpy as np

r = Renderer(144, 256)
samples = set()
for a, b in zip(cuts, cuts[1:]):
    assert frame(b) > frame(a)
    pixels = r.frame(movie((a + b) / 2))
    assert (
        len(pixels) == 144 * 256 * 3 and np.std(np.frombuffer(pixels, np.uint8)) > 2
    ), a
    samples.add(pixels)
assert len(samples) == len(cuts) - 1
print(f"{len(samples)} distinct shot previews passed")

from showcase import shot
from worlds import world
from profiles import CAST
from cast import person

new = set()
for idx in range(3):
    for view in (2, 0, 1):
        scene = shot(idx, view)
        pixels = r.frame(scene)
        assert np.std(np.frombuffer(pixels, np.uint8)) > 2
        new.add(pixels)
    assert r.frame(shot(idx, 0, 1.6, progress=0.84)) not in new
assert len(new) == 9
# Keep the seed and location fixed while changing the story's weather and lead.
a = world("shrine", "frost", "clear", seed=8)
b = world("shrine", "amber", "snow", seed=8)
assert a.data == b.data[: len(a.data)]
person(a, 0, (0, 0, 0), look=CAST["nova"])
a.cam = shot(0, 0).cam
assert r.frame(a) not in new
print("9 showcase frames, animation samples and a cast/weather swap passed")
