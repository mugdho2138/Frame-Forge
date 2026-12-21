"""Exercise the bundled scene at every cut without encoding a movie."""

from frameforge.examples.render import cuts, movie, Renderer, frame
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

from frameforge.examples.showcase import shot
from frameforge.environment.worlds import world
from frameforge.characters.profiles import CAST
from frameforge.characters.cast import person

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

from frameforge.examples.firefly import siblings, scene

# Check positions in world coordinates during the planted intervals.
anchors = {}
drift = []
for tick in range(193):
    for i, look, gait, base in siblings(tick / 48):
        for k in (-1, 1):
            z, lift, angle = gait.leg(k)
            assert lift >= 0
            p = base[2] + look.height * z
            if lift < 1e-9:
                if (i, k) in anchors:
                    drift.append(abs(anchors[i, k] - p))
                anchors[i, k] = p
            else:
                anchors.pop((i, k), None)
assert max(drift) < 1e-6
print("Maximum planted foot drift", max(drift))
assert len({r.frame(scene(t)) for t in (0, 2.4, 3.62, 5.61, 8.7, 9.81)}) == 6
print("Forest scene checks passed")

# A moving silhouette reveals coplanar hair/skin faces as a crosshatch.
# Compare in the rig's local space, independent of camera and head yaw.
from frameforge.characters.profiles import hairdo
from frameforge.core.engine import I, Stage

for look in CAST.values():
    scalp = Stage()
    hairdo(scalp.box, I, look, 5.94)
    for row in scalp.data:
        m = np.array(row[:12]).reshape(3, 4)
        if not np.allclose(m[:, :3], np.eye(3)):
            continue
        x, y, z = m[:, 3]
        w, h, d = np.array(row[12:15]) / 2
        if abs(x) - w < 0.605 and abs(y) - h < 0.57:
            assert abs(z + d - 0.55) > 0.004, (look.style, x, y, z + d)
print("Hairline depth clearance passed")

# A set rendered with culling must match the same geometry without culling.
for sample_time in [0.42, 3.6, 5.95, 8.11]:
    sample = scene(sample_time)
    clipped = r.frame(sample)
    sample.data.extend(sample.fixed.rows)
    del sample.fixed
    assert clipped == r.frame(sample), sample_time
print("Culled and unculled forest samples match")

# Iris alone opts into a closed, tapered mesh. Every edge should have two faces.
from frameforge.characters.iris_face import sculpt
from collections import Counter

assert {name for name, look in CAST.items() if look.face_model == "iris"} == {"iris"}
head = Stage()
sculpt(head, I, CAST["iris"])
edges = Counter()
for row in head.data:
    points = np.asarray(row[:12]).reshape(3, 4)[:, :3]
    for j in range(3):
        edges[tuple(sorted((tuple(points[j - 1]), tuple(points[j]))))] += 1
assert edges and set(edges.values()) == {2}
print("Iris face mesh is closed")

from tests.test_direction import Blocking
import unittest
suite = unittest.defaultTestLoader.loadTestsFromTestCase(Blocking)
from tests.test_edit import Production
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Production))
if not unittest.TextTestRunner().run(suite).wasSuccessful():
    raise SystemExit(1)

from tests.test_workflow import Workflow
if not unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Workflow)).wasSuccessful():
    raise SystemExit(1)
from frameforge.examples.cue_demo import scene as cue
assert list(r.frames([cue(t) for t in (0,.3,.7)],pipeline=True)) == [r.frame(cue(t)) for t in (0,.3,.7)]
print("Pipelined readback matches synchronous frames")

from tests.test_realism import Reality
if not unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Reality)).wasSuccessful():
    raise SystemExit(1)
