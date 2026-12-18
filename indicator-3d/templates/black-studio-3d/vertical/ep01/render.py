"""Blender background renderer. Arguments after -- are a new output directory and frame numbers."""

import sys, os, importlib, runpy
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
from timeline import position, N
from studio import hide, S, R, bpy

folder, *args = sys.argv[sys.argv.index("--") + 1 :]
Path(folder).mkdir(parents=True, exist_ok=False)
os.chdir(folder)
if args == ["cover"]:
    runpy.run_path(str(root / "cover.py"))
else:
    frames = [int(v) for v in args] if args else range(12, N)
    for i in frames:
        hide()
        key, t = position(i)
        mod = importlib.import_module("paths" if key == "shapes" else key)
        mod.draw(t)
        R.filepath = os.path.abspath(f"{i:05}.png")
        bpy.ops.render.render(write_still=True)
