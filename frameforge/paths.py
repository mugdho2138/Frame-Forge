"""Resolve bundled assets and legacy names without changing the working directory."""

from pathlib import Path
from importlib import import_module, util
import sys

ROOT = Path(__file__).resolve().parent.parent
MODULES = {
    "engine": "frameforge.core.engine",
    "actor": "frameforge.characters.actor",
    "captain": "frameforge.characters.captain",
    "cast": "frameforge.characters.cast",
    "expressions": "frameforge.characters.expressions",
    "films": "frameforge.characters.films",
    "iris_face": "frameforge.characters.iris_face",
    "profiles": "frameforge.characters.profiles",
    "grove": "frameforge.environment.grove",
    "harbor": "frameforge.environment.harbor",
    "places": "frameforge.environment.places",
    "streets": "frameforge.environment.streets",
    "workshop": "frameforge.environment.workshop",
    "worlds": "frameforge.environment.worlds",
    "crystal": "frameforge.physics.crystal",
    "motion": "frameforge.physics.motion",
    "realism": "frameforge.physics.realism",
    "direction": "frameforge.cinema.direction",
    "assemble": "frameforge.editor.assemble",
    "cutroom": "frameforge.editor.cutroom",
    "editorial": "frameforge.editor.editorial",
    "score": "frameforge.editor.score",
    "soundtrack_input": "frameforge.editor.soundtrack_input",
    "firefly_audio": "frameforge.editor.firefly_audio",
    "audit": "frameforge.quality.audit",
    "preflight": "frameforge.quality.preflight",
    "production": "frameforge.pipeline.production",
    "workflow": "frameforge.pipeline.workflow",
    "cue_demo": "frameforge.examples.cue_demo",
    "firefly": "frameforge.examples.firefly",
    "movie": "frameforge.examples.movie",
    "render": "frameforge.examples.render",
    "preview": "frameforge.examples.preview",
    "showcase": "frameforge.examples.showcase",
    "test_direction": "tests.test_direction",
    "test_edit": "tests.test_edit",
    "test_realism": "tests.test_realism",
    "test_workflow": "tests.test_workflow",
}
SHADERS = ROOT / "frameforge/core/shaders"


def module_name(name):
    return MODULES.get(name, name)


def load_scene(name):
    adapters = str(ROOT / "frameforge/legacy/adapters")
    if adapters not in sys.path:
        sys.path.append(adapters)
    # User-authored modules in the current folder take precedence over legacy aliases.
    if "." not in name and (Path.cwd() / (name + ".py")).is_file():
        return import_module(name)
    return import_module(module_name(name))


def module_spec(name):
    if "." not in name and (Path.cwd() / (name + ".py")).is_file():
        return util.find_spec(name)
    return util.find_spec(module_name(name))


def dependency(name):
    p = Path(name)
    if p.is_file():
        return p
    if p.name == str(p):
        if p.suffix in (".frag", ".vert") and (SHADERS / p).is_file():
            return SHADERS / p
        if p.suffix == ".py" and p.stem in MODULES:
            return ROOT / (MODULES[p.stem].replace(".", "/") + ".py")
    return p
