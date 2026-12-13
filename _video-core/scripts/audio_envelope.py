#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/audio_envelope.py
Free 30fps voiceover RMS energy envelope extractor.
Reads <proj>/assets/audio/timeline.json + seg*.mp3 and writes <proj>/assets/audio_env.js
so WebGL specular relighting, callout pings, and particle fields breathe with narrator cadence.
"""
import argparse
import json
import math
import os
import struct
import subprocess
import sys


def decode_rms_frames(audio_path: str, fps: int = 30, sr: int = 8000):
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", audio_path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"
    ]
    raw = subprocess.check_output(cmd)
    n_samples = len(raw) // 2
    if n_samples == 0:
        return []
    samples = struct.unpack(f"<{n_samples}h", raw)
    step = max(1, sr // fps)
    rms = []
    for i in range(0, n_samples, step):
        chunk = samples[i:i + step]
        if not chunk:
            break
        acc = sum(s * s for s in chunk) / len(chunk)
        rms.append(math.sqrt(acc) / 32768.0)
    return rms


def build_envelope(proj: str, fps: int = 30):
    tl_path = os.path.join(proj, "assets", "audio", "timeline.json")
    if not os.path.exists(tl_path):
        sys.exit(f"Missing timeline.json: {tl_path}")
    tl = json.load(open(tl_path, encoding="utf-8"))
    total_dur = float(tl["total_duration"])
    total_frames = int(math.ceil(total_dur * fps)) + 1
    buf = [0.0] * total_frames

    for seg in tl.get("segments", []):
        apath = seg["file"]
        if not os.path.isabs(apath):
            apath = os.path.join(proj, apath)
        if not os.path.exists(apath):
            continue
        start_f = int(round(float(seg["start"]) * fps))
        vals = decode_rms_frames(apath, fps=fps)
        for idx, v in enumerate(vals):
            pos = start_f + idx
            if 0 <= pos < total_frames:
                buf[pos] = max(buf[pos], v)

    # Smooth with 3-frame attack / 5-frame release EMA for silky visual breathing
    smooth = [0.0] * total_frames
    cur = 0.0
    for i, v in enumerate(buf):
        alpha = 0.45 if v > cur else 0.18
        cur = cur + alpha * (v - cur)
        smooth[i] = cur

    nz = sorted(v for v in smooth if v > 0.004)
    p92 = nz[int(len(nz) * 0.92)] if nz else 0.2
    scale = max(p92, 0.05)

    digits = []
    for v in smooth:
        norm = max(0.0, min(1.0, v / scale))
        digits.append(str(min(9, int(round(norm * 9)))))

    out_path = os.path.join(proj, "assets", "audio_env.js")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("/* Auto-generated 30fps voice energy envelope (0..9 per frame) */\n")
        f.write(f'window.__VOICE_ENV = {{ fps: {fps}, data: "{"".join(digits)}" }};\n')
    print(f"[OK] Wrote {out_path} ({total_frames} frames, {len(digits) / 1024:.1f} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proj", help="Project directory containing assets/audio/timeline.json")
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()
    build_envelope(args.proj, fps=args.fps)


if __name__ == "__main__":
    main()
