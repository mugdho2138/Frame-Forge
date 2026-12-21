"""Check exactly the tracked snapshot, then publish without force."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
import sys
from zipfile import ZipFile

def git(*args):
    return sp.check_output(["git", *args], text=True).strip()

if git("branch", "--show-current") != "main":
    sys.exit("Publish from main only.")
rev = git("rev-parse", "HEAD")
with TemporaryDirectory() as folder:
    file = Path(folder) / "source.zip"
    git("archive", "--format=zip", "-o", str(file), rev)
    with ZipFile(file) as archive:
        archive.extractall(folder)
    sp.run([sys.executable, "check.py"], cwd=folder, check=True)
git("push", "origin", rev + ":refs/heads/main")
if git("ls-remote", "origin", "refs/heads/main").split()[0] != rev:
    sys.exit("Remote changed. Check GitHub.")
print("Published", rev)
