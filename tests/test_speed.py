"""Level of detail, cell culling and shared skinned meshes must not change what a viewer sees."""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path
import numpy as np
from frameforge.core.cinematic import Film, Mesh, split
from frameforge.core.engine import Renderer, T, V


def quad(w, h, n=1, skin=False, z=0.0):
    """A flat w by h panel made of n strips."""
    rows, tris = [], []
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        for x, y in ((x0, 0), (x1, 0), (x1, h), (x0, h)):
            rows.append([x, y, z, 0, 0, 1, 0.8, 0.1, 0.1, 0.8, 0, 0, 0] + ([0, 0, 0, 0, 1, 0, 0, 0] if skin else []))
        k = 4 * i
        tris += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    return Mesh(rows, tris, skin)


class Speed(unittest.TestCase):
    def test_fine_object_keeps_its_surface(self):
        m = quad(1, 1, 500)
        kind = next(iter(m.ranges))
        self.assertGreaterEqual(m.upto(kind, 10.0, 0.93) / len(m.tris), 0.93)
        self.assertEqual(m.upto(kind, 0.0), len(m.tris))

    def test_slivers_go_first(self):
        big, thin = quad(1, 1), quad(0.001, 1)
        m = Mesh(np.concatenate([thin.rows, big.rows]), np.concatenate([thin.tris, big.tris + len(thin.rows)]))
        kind = next(iter(m.ranges))
        self.assertEqual(m.upto(kind, 0.01, 0.9), 2)

    def test_cells_hold_every_triangle(self):
        m = quad(40, 4, 6000)
        self.assertEqual(sum(len(q.tris) for q in split(m, 3.0)), len(m.tris))
        self.assertEqual(sum(len(q.tris) for q in m.parts()[0]), len(m.tris))
        self.assertGreater(len(m.parts()[0]), 1)

    def test_two_characters_share_a_mesh_and_keep_their_poses(self):
        m, r = quad(0.5, 1, skin=True), Renderer(160, 96)
        def film(xs):
            s = Film(); s.cam = (V(0, 0.5, 4), V(0, 0.5, 0), 45)
            for x in xs:
                s.draw(m, bones=np.array([T(x, 0, 0)]))
            return np.frombuffer(r.frame(s), "u1").reshape(96, 160, 3).astype(int)
        empty, both = film([]), film([-1, 1])
        change = np.abs(both - empty).max(2) > 25
        self.assertGreater(change[:, :80].sum(), 100)
        self.assertGreater(change[:, 80:].sum(), 100)

    def test_fast_command(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "tiny_film.py").write_text("from frameforge.core.cinematic import Film\nfrom frameforge.core.engine import V\ndef scene(t):\n    s = Film(); s.t = t; s.cam = (V(0, 1, 4), V(0, 1, 0), 45); return s\n")
            env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(Path(__file__).parents[1]), os.environ.get("PYTHONPATH", "")]))
            subprocess.run([sys.executable, "-m", "frameforge.pipeline.fast", "tiny_film:scene", "0", "0.4", "--size", "96x64", "--output", "t.mp4"], cwd=d, env=env, check=True, stdout=subprocess.DEVNULL)
            self.assertGreater(Path(d, "t.mp4").stat().st_size, 500)

            # A 0.2 second voice track must leave the final 1.8 seconds of action intact.
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                            "anullsrc", "-t", "0.2", "short.wav"], cwd=d, check=True)
            subprocess.run([sys.executable, "-m", "frameforge.pipeline.fast", "tiny_film:scene",
                            "0", "2", "--size", "96x64", "--workers", "1", "--audio",
                            "short.wav", "--output", "tail.mp4"], cwd=d, env=env, check=True)
            frames = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                              "-show_entries", "stream=nb_frames", "-of",
                                              "csv=p=0", "tail.mp4"], cwd=d)
            self.assertEqual(int(frames), 20)


if __name__ == "__main__":
    unittest.main()
