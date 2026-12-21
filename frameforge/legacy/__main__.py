import sys, runpy
from pathlib import Path
from frameforge.paths import ROOT
sys.path.insert(0,str(Path(__file__).with_name("adapters")))
if len(sys.argv)<2: raise SystemExit("Usage: python -m frameforge.legacy script.py [args]")
script=sys.argv[1]
sys.argv=sys.argv[1:]
if Path(script).is_file():
    sys.path.insert(0,str(Path(script).resolve().parent))
    runpy.run_path(script,run_name="__main__")
else:runpy.run_module(__import__("frameforge.paths",fromlist=["module_name"]).module_name(Path(script).stem),run_name="__main__")
