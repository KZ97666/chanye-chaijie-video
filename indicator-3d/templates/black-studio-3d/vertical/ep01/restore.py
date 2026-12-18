"""Create an isolated workspace with verified original, untracked source assets."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import subtitles
from timeline import cues
import argparse, hashlib, json, shutil

home = Path(__file__).parent


def prepare(source, dest):
    manifest = json.loads((home / "lock.json").read_text())["media"]
    paths = {}
    for name, digest in manifest.items():
        if (source / "v6").is_dir():
            p = source / "v6" / name
            if name in ("head.mp4", "cover.png"):
                p = source / "swap" / ("h.mp4" if name == "head.mp4" else name)
        else:
            p = source / name
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Missing or changed local input: {p}")
        paths[name] = p
    dest.mkdir(parents=True, exist_ok=False)
    for name, p in paths.items():
        (dest / name).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(p, dest / name)
    (dest / "final.srt").write_bytes(subtitles(cues))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    opts = parser.parse_args()
    prepare(opts.source, opts.dest)
