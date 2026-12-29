"""Blender -b --python-exit-code 1 -P stage.py -- PROJECT OUTPUT [frames... | cover]"""

import importlib.util
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio as st
from common import read, require, digest, write

folder, dest, *frames = sys.argv[sys.argv.index("--") + 1 :]
root = Path(folder).resolve()
out = Path(dest).resolve()
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import benchmark
require(digest(benchmark.verify(root,read(root/"project.json")["title"])) == digest(root/"开工.json"), "请核对本集开工记录")
spec = importlib.util.spec_from_file_location("episode", root / "animation.py")
episode = importlib.util.module_from_spec(spec)
spec.loader.exec_module(episode)
out.mkdir(parents=True, exist_ok=False)
os.chdir(out)
if frames == ["cover"]:
    st.R.resolution_y = 1440
    st.cam.data.ortho_scale = 14.4
    st.S.eevee.taa_render_samples = 36
    episode.cover(st)
    st.R.filepath = str(out / "hero.png")
    st.bpy.ops.render.render(write_still=True)
else:
    plan = read(root / "timeline.json")
    require(
        plan["inputs"]["animation.py"] == digest(root / "animation.py"),
        "动画脚本已变，请刷新时间轴",
    )
    write(
        out / "render.json",
        dict(timeline=digest(root / "timeline.json"), animation=digest(root / "animation.py")),
    )
    for i in map(int, frames) if frames else range(12, plan["frames"]):
        require(12 <= i < plan["frames"], "帧号越界")
        st.hide()
        episode.draw(st, i / 24, plan)
        st.R.filepath = str(out / f"{i:05}.png")
        st.bpy.ops.render.render(write_still=True)
