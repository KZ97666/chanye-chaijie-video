#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/prep_flow_clip.py
Normalize a downloaded Google Flow (Veo / Omni) MP4 clip into a deterministic
Feimao 16:9 1920x1080 30fps yuv420p muted clip for HyperFrames Track 1, and
extract start/mid/end inspection PNGs for visual QA.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def probe_video(path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    vstreams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    if not vstreams:
        raise ValueError(f"输入文件不含有效视频流: {path}")
    vs = vstreams[0]
    dur = float(vs.get("duration") or data.get("format", {}).get("duration") or 0)
    return {
        "width": int(vs.get("width", 0)),
        "height": int(vs.get("height", 0)),
        "fps": vs.get("r_frame_rate", ""),
        "duration": dur,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Normalize Google Flow MP4 for HyperFrames Track 1 (1920x1080 30fps muted)")
    ap.add_argument("input", help="Source MP4 downloaded from Google Flow")
    ap.add_argument("--out", required=True, help="Destination path inside project (e.g. $PROJECT/assets/clips/flow_01.mp4)")
    ap.add_argument("--trim-start", type=float, default=0.0, help="Trim start seconds inside source clip (default 0)")
    ap.add_argument("--trim-end", type=float, default=0.0, help="Optional max output duration in seconds (0 = full clip)")
    ap.add_argument("--start", type=float, default=0.0, help="Timeline data-start in HyperFrames index.html (for snippet)")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--thumbs", default="", help="Optional output folder for start/mid/end QA PNGs")
    args = ap.parse_args()

    src = Path(args.input).expanduser().resolve()
    dst = Path(args.out).expanduser().resolve()
    if not src.is_file() or src.stat().st_size == 0:
        print(f"[ERROR] 找不到源视频: {src}", file=sys.stderr)
        return 1

    low_name = dst.name.lower()
    if any(tok in low_name for tok in ("blender", "cycles", "d1")):
        print(f"[ERROR] 输出文件名不得包含禁用旧工艺关键字: {dst.name}", file=sys.stderr)
        return 1

    src_info = probe_video(src)
    dst.parent.mkdir(parents=True, exist_ok=True)

    # Scale with lanczos + center crop to exact 16:9, lock constant 30fps, strip audio
    vf = (
        f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={args.width}:{args.height},"
        f"fps={args.fps},"
        f"setsar=1"
    )
    cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error"]
    if args.trim_start > 0:
        cmd += ["-ss", f"{args.trim_start:.3f}"]
    cmd += ["-i", str(src)]
    if args.trim_end > 0:
        cmd += ["-t", f"{args.trim_end:.3f}"]
    cmd += [
        "-an",
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", str(args.crf),
        "-pix_fmt", "yuv420p",
        "-g", "15",
        "-keyint_min", "15",
        "-movflags", "+faststart",
        str(dst),
    ]
    subprocess.check_call(cmd)

    out_info = probe_video(dst)
    print(f"[OK] Flow clip normalized: {dst}")
    print(f"     Source: {src_info['width']}x{src_info['height']} @ {src_info['fps']} ({src_info['duration']:.2f}s)")
    print(f"     Output: {out_info['width']}x{out_info['height']} @ {out_info['fps']} ({out_info['duration']:.2f}s, muted, yuv420p)")

    if args.thumbs:
        tdir = Path(args.thumbs).expanduser().resolve()
        tdir.mkdir(parents=True, exist_ok=True)
        dur = out_info["duration"]
        stamps = [("start", min(0.25, dur * 0.1)), ("mid", dur * 0.5), ("end", max(0.0, dur - 0.25))]
        for label, ts in stamps:
            png = tdir / f"{dst.stem}_{label}.png"
            subprocess.check_call([
                "ffmpeg", "-y", "-nostdin", "-v", "error",
                "-ss", f"{ts:.3f}", "-i", str(dst),
                "-frames:v", "1", str(png),
            ])
        print(f"     QA frames saved to: {tdir}/{dst.stem}_(start|mid|end).png")

    rel = f"assets/clips/{dst.name}"
    vid_id = f"v-{dst.stem.replace('_', '-')}"
    print("\n--- HyperFrames Track 1 snippet ---")
    print(
        f'<video id="{vid_id}" class="clip" src="{rel}" '
        f'data-start="{args.start:.2f}" data-duration="{out_info["duration"]:.2f}" '
        f'data-track-index="1" style="z-index:5; object-fit:cover;" muted></video>'
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
