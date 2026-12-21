"""Render selected shots on a workstation or an existing cloud workspace."""

from pathlib import Path
import importlib, json, argparse, subprocess as sp
from cutroom import Edit, bake
from editorial import export


def shots(project, cache, *, only=(), width=810, fps=60):
    if width % 18 or width < 36 or not isinstance(fps, int) or fps <= 0:
        raise ValueError("use an even 9:16 size and positive integer frame rate")
    height = width * 16 // 9
    names = [item["id"] for item in project["shots"]]
    if len(names) != len(set(names)) or set(only) - set(names):
        raise ValueError("duplicate or unknown shot")
    paths = {}
    renderer = None
    for spec in project["shots"]:
        name = spec["id"]
        if only and name not in only:
            continue
        frames = spec["frames"]
        if not isinstance(frames, int) or frames < 2:
            raise ValueError(name)
        module = importlib.import_module(spec["module"])
        deps = [
            Path(__file__),
            Path(module.__file__),
            *project["dependencies"],
            *spec.get("dependencies", []),
        ]
        settings = dict(frames=frames, fps=fps, width=width, height=height, shot=spec)

        def render(path):
            nonlocal renderer
            from engine import Renderer
            from direction import Direction

            if renderer is None:
                renderer = Renderer(width, height)
            director = Direction()
            cmd = [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-s",
                f"{width}x{height}",
                "-pix_fmt",
                "rgb24",
                "-r",
                str(fps),
                "-i",
                "-",
                "-vf",
                "vflip",
                "-c:v",
                "libx264",
                "-threads",
                "3",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                str(path),
            ]
            enc = sp.Popen(cmd, stdin=sp.PIPE)
            try:
                for i in range(frames):
                    s = module.scene(i / fps, **spec.get("args", {}))
                    s.shot = spec["id"] + "/" + getattr(s, "shot", "default")
                    s.rules = getattr(s, "rules", {})
                    s.direction = director
                    s.presentation_time = i / fps
                    enc.stdin.write(renderer.frame(s))
            finally:
                enc.stdin.close()
                code = enc.wait()
            if code:
                raise RuntimeError(f"encoder failed for {name}")

        paths[name] = str(bake(cache, name, deps, settings, render))
        print(name, paths[name], flush=True)
    return paths


def assemble(project, paths, output, width=810, fps=60):
    lengths = {s["id"]: s["frames"] for s in project["shots"]}
    edits = []
    for row in project["edit"]:
        row = dict(row)
        name = row.pop("id")
        start = row.pop("start", 0)
        stop = row.pop("stop", lengths[name])
        edits.append(
            Edit(paths[name], start, stop, row.pop("frames", stop - start), **row)
        )
    words = (
        json.loads(Path(project["words"]).read_text(encoding="utf8"))
        if project.get("words")
        else None
    )
    export(
        edits,
        output,
        width=width,
        height=width * 16 // 9,
        fps=fps,
        mix=project.get("mix"),
        words=words,
        accent=project.get("accent", ()),
        extra=project.get("extra", ()),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--output", default="cut.mp4")
    ap.add_argument("--cache", default=".shot-cache")
    ap.add_argument("--only", nargs="+", default=[])
    ap.add_argument("--draft", action="store_true")
    args = ap.parse_args()
    project = json.loads(Path(args.project).read_text(encoding="utf8"))
    width = 270 if args.draft else project.get("width", 810)
    fps = project.get("fps", 60)
    paths = shots(project, args.cache, only=args.only, width=width, fps=fps)
    if not args.only:
        assemble(project, paths, args.output, width, fps)
