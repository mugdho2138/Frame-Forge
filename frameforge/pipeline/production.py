"""Render selected shots on a workstation or an existing cloud workspace."""

from pathlib import Path
from frameforge.paths import load_scene, dependency
import importlib, json, argparse, os, subprocess as sp
from frameforge.editor.cutroom import Edit, bake
from frameforge.editor.editorial import export
from frameforge.pipeline.workflow import sources, deliver, doctor
from frameforge.quality.preflight import check_stage, inspect


def shots(project, cache, *, only=(), width=810, fps=60, sync=False):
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
        module = load_scene(spec["module"])
        deps = [
            __file__,
            "engine.py",
            "direction.py",
            "frameforge/paths.py",
            "realism.py",
            "preflight.py",
            "box.vert",
            "paint.frag",
            "depth.frag",
            "post.frag",
            *sources(module.__file__),
            *project.get("dependencies", []),
            *spec.get("dependencies", []),
        ]
        settings = dict(frames=frames, fps=fps, width=width, height=height, shot=spec)
        if os.environ.get("FRAMEFORGE_QUALITY"):
            settings["quality"] = float(os.environ["FRAMEFORGE_QUALITY"])

        def render(path):
            nonlocal renderer
            from frameforge.core.engine import Renderer
            from frameforge.cinema.direction import Direction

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

            def stages():
                for i in range(frames):
                    t = (i + spec.get("offset", 0)) / fps
                    s = module.scene(t, **spec.get("args", {}))
                    s.shot = spec["id"] + "/" + getattr(s, "shot", "default")
                    s.rules = getattr(s, "rules", {})
                    check_stage(s, spec)
                    s.direction = director
                    s.presentation_time = i / fps
                    yield s

            try:
                for raw in renderer.frames(stages(), pipeline=False if sync else None):
                    enc.stdin.write(raw)
            finally:
                enc.stdin.close()
                code = enc.wait()
            if code:
                raise RuntimeError(f"encoder failed for {name}")

        paths[name] = str(bake(cache, name, sorted(set(map(str,map(dependency,deps)))), settings, render))
        print(name, paths[name], flush=True)
    return paths


def half_rate(project):
    """The same film at half the frame rate. Scene time, cues and sound are unchanged."""
    fps = project.get("fps", 60)
    if fps % 2:
        raise ValueError("--fast needs an even project frame rate")
    out = json.loads(json.dumps(project))
    out["fps"] = fps // 2
    for row in out["shots"] + out["edit"]:
        for key in ("frames", "offset", "start", "stop"):
            if key in row:
                row[key] = row[key] // 2
    return out


def assemble(project, paths, output, width=810, fps=60, draft=False):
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
        draft=draft,
        mix=project.get("mix"),
        words=words,
        accent=project.get("accent", ()),
        extra=project.get("extra", ()),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?")
    ap.add_argument("--doctor", action="store_true")
    ap.add_argument("--story-check", action="store_true", help="validate and print the timed story plan, without rendering")
    ap.add_argument("--review", action="store_true")
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument(
        "--every-frame",
        action="store_true",
        help="check all source frames in preflight",
    )
    ap.add_argument("--sync", action="store_true")
    ap.add_argument(
        "--rebuild", action="store_true", help="use an isolated fresh cache"
    )
    ap.add_argument("--workers", type=int, default=1, help="render uncached shots in parallel processes (try 1 per 2 CPU cores)")
    ap.add_argument("--output", default="cut.mp4")
    ap.add_argument("--cache", default=".shot-cache")
    ap.add_argument("--only", nargs="+", default=[])
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--fast", action="store_true", help="half frame rate and lighter CPU shading, full output size")
    args = ap.parse_args()
    if args.doctor:
        doctor()
        raise SystemExit()
    if not args.project:
        ap.error("supply project JSON or --doctor")
    import time

    if args.rebuild:
        args.cache = str(Path(args.cache) / str(time.time_ns()))
    project = json.loads(Path(args.project).read_text(encoding="utf8"))
    if project.get("story_plan"):
        from frameforge.cinema.story import check_file
        check_file(Path(args.project).resolve().parent / project["story_plan"],
                   project, verbose=args.story_check)
    elif args.story_check:
        ap.error("project requires a story_plan path")
    if args.story_check:
        raise SystemExit()
    if args.fast:
        project = half_rate(project)
        os.environ.setdefault("FRAMEFORGE_QUALITY", "0.6")
    width = 270 if args.draft else project.get("width", 810)
    fps = project.get("fps", 60)

    if args.preflight:
        inspect(project, args.only, exhaustive=args.every_frame)
        raise SystemExit()

    def parallel():
        """Longest shots first; each worker fills the shared shot cache."""
        import sys
        from concurrent.futures import ThreadPoolExecutor

        ids = [s["id"] for s in sorted(project["shots"], key=lambda s: -s["frames"]) if not args.only or s["id"] in args.only]
        base = [sys.executable, "-m", "frameforge", args.project, "--cache", args.cache]
        base += ["--draft"] * args.draft + ["--sync"] * args.sync + ["--fast"] * args.fast
        with ThreadPoolExecutor(args.workers) as pool:
            for r in pool.map(lambda i: sp.run([*base, "--only", i]).returncode, ids):
                if r:
                    raise RuntimeError("a render worker failed")

    def render_selected():
        if args.workers > 1:
            parallel()
        return shots(
            project, args.cache, only=args.only, width=width, fps=fps, sync=args.sync
        )

    if args.only:
        render_selected()
    else:
        deliver(
            project,
            args.output,
            args.cache,
            width,
            fps,
            args.draft,
            lambda out: assemble(
                project, render_selected(), out, width, fps, args.draft
            ),
        )
        if args.review:
            from frameforge.pipeline.workflow import review

            review(args.output, project)
