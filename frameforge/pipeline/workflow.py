"""Small, offline helpers for repeatable assistant-driven renders."""

import ast, hashlib, json, os, shutil, subprocess as sp, tempfile, time
from pathlib import Path
from frameforge.paths import module_spec, dependency, ROOT
from frameforge.editor.cutroom import inspect_clip, Edit


def sources(filename):
    """Follow ordinary project imports, even imports inside scene()."""
    root = Path.cwd().resolve()
    pending = [dependency(filename).resolve()]
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        tree = ast.parse(path.read_bytes())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = (
                    ([node.module] + [node.module + "." + a.name for a in node.names])
                    if node.module
                    else []
                )
            else:
                continue
            for name in names:
                src = root.joinpath(*name.split(".")).with_suffix(".py")
                if not src.is_file():
                    src = dependency(name + ".py")
                if not src.is_file():
                    src = ROOT.joinpath(*name.split(".")).with_suffix(".py")
                if src.is_file():
                    pending.append(src)
    return sorted(os.path.relpath(path, root).replace(os.sep, "/") for path in seen)


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def identity(project, width, fps, draft):
    files = [
        "frameforge/pipeline/production.py",
        "frameforge/paths.py",
        "workflow.py",
        "engine.py",
        "direction.py",
        "realism.py",
        "preflight.py",
        "editorial.py",
        "cutroom.py",
        "box.vert",
        "depth.frag",
        "paint.frag",
        "post.frag",
        *project.get("dependencies", []),
    ]
    import importlib.util

    for spec in project["shots"]:
        module = module_spec(spec["module"])
        if not module or not module.origin:
            raise ValueError("missing module " + spec["module"])
        files.extend(sources(module.origin))
        files.extend(spec.get("dependencies", []))
    for k in ("words", "mix"):
        if project.get(k):
            files.append(project[k])
    if project.get("words"):
        files.extend(Path("fonts").glob("*.*"))
    return hashlib.sha256(
        json.dumps(
            [
                project,
                width,
                fps,
                draft,
                [(p, digest(dependency(p))) for p in sorted(set(map(str, files)))],
            ],
            sort_keys=True,
        ).encode()
    ).hexdigest()


def validate(project, fps):
    lengths = {}
    for s in project["shots"]:
        name = s["id"]
        if not name or Path(name).name != name or name in lengths:
            raise ValueError("bad shot ID " + name)
        lengths[name] = s["frames"]
        if not isinstance(s["frames"], int) or s["frames"] < 2:
            raise ValueError(name)
    frames = 0
    for row in project["edit"]:
        r = dict(row)
        name = r.pop("id")
        start = r.pop("start", 0)
        stop = r.pop("stop", lengths[name])
        clip = Edit(name, start, stop, r.pop("frames", stop - start), **r)
        if (
            stop > lengths[name]
            or not all(type(x) is int for x in (start, stop, clip.frames))
            or type(clip.reverse) is not bool
        ):
            raise ValueError("bad edit " + name)
        clip.indices()
        frames += clip.frames
    if frames == 0:
        raise ValueError("empty timeline")
    if project.get("words"):
        from frameforge.editor.editorial import captions

        with tempfile.TemporaryDirectory() as tmp:
            captions(
                json.loads(Path(project["words"]).read_text(encoding="utf8")),
                frames / fps,
                Path(tmp) / "test.ass",
            )
    return frames


def deliver(project, output, cache, width, fps, draft, build):
    frames = validate(project, fps)
    key = identity(project, width, fps, draft)
    dest = Path(output).resolve()
    if dest.suffix.lower() != ".mp4":
        raise ValueError("output must be MP4")
    receipt = Path(cache) / (
        "export-" + hashlib.sha256(str(dest).encode()).hexdigest()[:24] + ".json"
    )
    if dest.is_file() and receipt.is_file():
        try:
            old = json.loads(receipt.read_text())
        except (OSError, ValueError):
            old = {}
        if (
            isinstance(old, dict)
            and old.get("key") == key
            and old.get("sha256") == digest(dest)
        ):
            print("Verified existing export", dest)
            return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp) / "result.mp4"
        build(out)
        w = width if draft else 1080
        if inspect_clip(out) != (frames, w, w * 16 // 9, fps):
            raise ValueError("wrong export format or duration")
        if identity(project, width, fps, draft) != key:
            raise RuntimeError("source changed during render")
        record = dict(key=key, sha256=digest(out), frames=frames, width=w, fps=fps)
        os.replace(out, dest)
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps(record))
    print("Verified new export", dest, frames, "frames")


def doctor():
    for tool in ["ffprobe", "ffmpeg"]:
        if not shutil.which(tool):
            raise SystemExit("Missing " + tool + " on PATH")
    for flag, needle in [("-encoders", "libx264 "), ("-filters", " ass ")]:
        if needle not in sp.check_output(
            ["ffmpeg", "-hide_banner", flag], text=True, errors="replace"
        ):
            raise SystemExit("FFmpeg missing " + needle)
    from frameforge.core.engine import Renderer
    from frameforge.examples.cue_demo import scene

    r = Renderer(270, 480)
    print(
        "Software renderer detected. Check GPU drivers and local desktop access."
        if r.software
        else "No known software renderer detected."
    )
    frames = [scene(i / 12) for i in range(8)]
    base = list(r.frames(frames, pipeline=False))
    start = time.perf_counter()
    sample = list(r.frames(frames))
    if sample != base or len(set(base)) < 2:
        raise SystemExit("Frame parity failed. Try --sync.")
    print(
        "RGB parity passed. Demo only, %.1f fps at 270x480."
        % (len(sample) / (time.perf_counter() - start))
    )


def review(path, project):
    """Read rendered pixels from the encoded movie, one strip per edit."""
    from PIL import Image, ImageDraw
    import numpy as np

    review_key = hashlib.sha256(
        json.dumps(
            [digest(path), project["edit"], project["shots"], digest(__file__)],
            sort_keys=True,
        ).encode()
    ).hexdigest()
    receipt = Path(path).with_suffix(".review.json")
    if receipt.is_file():
        try:
            record = json.loads(receipt.read_text())
            if record.get("key") == review_key and all(
                Path(f).is_file() and digest(f) == h for f, h in record["sheets"]
            ):
                for f, h in record["sheets"]:
                    print("Inspect cached", f)
                return
        except (ValueError, OSError, KeyError, TypeError):
            pass
    lengths = {s["id"]: s["frames"] for s in project["shots"]}
    picks = {}
    start = 0
    for i, row in enumerate(project["edit"]):
        count = row.get(
            "frames", row.get("stop", lengths[row["id"]]) - row.get("start", 0)
        )
        for col, fraction in enumerate((0.12, 0.5, 0.88)):
            frame = start + round(fraction * (count - 1))
            picks.setdefault(frame, []).append((i, col, row["id"]))
        start += count
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "3",
        "-i",
        str(path),
        "-filter_threads",
        "1",
        "-vf",
        "scale=162:288:flags=area",
        "-an",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    sheets = {}
    with sp.Popen(cmd, stdout=sp.PIPE) as p:
        try:
            for index in range(start):
                raw = p.stdout.read(162 * 288 * 3)
                if len(raw) != 162 * 288 * 3:
                    raise ValueError(f"short decode at {index}")
                if index not in picks:
                    continue
                im = Image.frombytes("RGB", (162, 288), raw)
                if np.std(np.asarray(im)) < 2:
                    print("Inspect flat frame", index)
                for row, col, name in picks[index]:
                    page = row // 5
                    if page not in sheets:
                        sheets[page] = Image.new(
                            "RGB",
                            (486, 312 * min(5, len(project["edit"]) - 5 * page)),
                            "#151821",
                        )
                    x, y = 162 * col, 312 * (row % 5)
                    sheet = sheets[page]
                    sheet.paste(im, (x, y))
                    ImageDraw.Draw(sheet).text(
                        (x + 4, y + 292), f"{index} {name[:16]}", fill="white"
                    )
            if p.stdout.read(1) or p.wait():
                raise ValueError("unexpected movie length or decode failure")
        finally:
            if p.poll() is None:
                p.kill()
    saved = []
    for page, sheet in sheets.items():
        out = Path(path).with_suffix(f".review-{page+1}.jpg")
        sheet.save(out, quality=94)
        print("Inspect", out)
        saved.append((str(out.resolve()), digest(out)))
    receipt.write_text(json.dumps({"key": review_key, "sheets": saved}))
