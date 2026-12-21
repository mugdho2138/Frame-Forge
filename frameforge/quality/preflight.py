"""Cheap scene-only checks before allocating the renderer or encoder."""

from frameforge.paths import load_scene
import math
from frameforge.cinema.direction import Direction
from frameforge.physics.realism import check_markers
from frameforge.pipeline.workflow import validate


def check_stage(stage, spec):
    if "realism" in spec:
        check_markers(getattr(stage, "physical", {}), spec["realism"])


def inspect(project, only=(), *, exhaustive=False):
    fps = project.get("fps", 60)
    validate(project, fps)
    if set(only) - {s["id"] for s in project["shots"]}:
        raise ValueError("unknown shot selected")
    count = 0
    for spec in project["shots"]:
        if only and spec["id"] not in only:
            continue
        module = load_scene(spec["module"])
        n = spec["frames"]
        samples = (
            range(n)
            if exhaustive
            else sorted(set([0, n - 1, *range(0, n, max(1, fps // 4))]))
        )
        guard = Direction()
        for i in samples:
            s = module.scene((i + spec.get("offset", 0)) / fps, **spec.get("args", {}))
            try:
                check_stage(s, spec)
                guard.check(
                    spec["id"] + "/" + getattr(s, "shot", "default"),
                    i / fps,
                    s.cam,
                    **getattr(s, "rules", {}),
                )
            except ValueError as e:
                raise ValueError(f"{spec['id']} frame {i}: {e}") from e
            count += 1
    print(
        f"Preflight passed {count} scene samples. Physical checks cover declared markers only."
    )
