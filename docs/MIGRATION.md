# v0.11 migration

The implementations are organized in the frameforge package. Run all commands from the repository root. The runner `python -m frameforge` and the original `python production.py` both work. The example manifests retain their existing filenames. Old flat module names in a manifest and old shader/core dependency names resolve automatically. New scene modules can use package-qualified imports.

For existing stand-alone scripts using imports such as `from engine import Renderer`, run `python -m frameforge.legacy path/to/script.py`. The adapter exposes the original module names, including the renderer, without duplicate implementations. Legacy bundled commands can run with `python -m frameforge.legacy firefly.py 216 48` or `python -m frameforge.legacy preview.py 9.52`.

To migrate imports in new code use `from frameforge.core.engine import Renderer, Stage`, `from frameforge.characters.cast import person`, `from frameforge.environment.worlds import world`, and `from frameforge.physics.motion import Walk`. Existing exported cloud archives can continue to run independently from their original source. A source move changes dependencies and can cause a one-time cache miss; keep older private projects/clean takes intact. Scripts that read shaders by their old root filenames must point to frameforge/core/shaders.
