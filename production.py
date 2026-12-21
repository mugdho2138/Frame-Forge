"""Compatibility entry point; implementation in frameforge.pipeline."""
import runpy
if __name__ == "__main__":
    runpy.run_module("frameforge.pipeline.production",run_name="__main__")
else:
    from frameforge.pipeline.production import *
