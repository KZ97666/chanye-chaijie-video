#!/usr/bin/env python3
"""2-pass linear -15.5 LUFS (TP <= -1.5 dB) MP4 mastering + final frame extraction.

Usage:
  python3 master_mp4.py --in raw_render.mp4 --out output-ma-ep03-3d-3x4.mp4 --verify 0.05,60,180
"""
import argparse
import json
import os
import re
import subprocess


def measure_loudness(path: str) -> dict:
    p = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", path, "-vn",
        "-af", "loudnorm=I=-15.5:TP=-1.5:LRA=11:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        raise RuntimeError("Failed to parse loudnorm JSON from ffmpeg stderr")
    return json.loads(m.group(0))


def main():
    ap = argparse.ArgumentParser(description="Master HyperFrames MP4 to -15.5 LUFS +faststart")
    ap.add_argument("--in", dest="src", required=True, help="Input raw rendered MP4")
    ap.add_argument("--out", dest="dst", required=True, help="Output mastered MP4")
    ap.add_argument("--verify", default="0.05,90,220", help="Comma-separated timestamps to extract PNG verification frames")
    ap.add_argument("--verify-dir", default="", help="Optional folder for extracted verification PNGs")
    args = ap.parse_args()

    st = measure_loudness(args.src)
    ii, tp, lra, th, off = st["input_i"], st["input_tp"], st["input_lra"], st["input_thresh"], st["target_offset"]
    print(f"Pass 1 measured: {ii} LUFS | TP {tp} dB")

    af = (
        f"loudnorm=I=-15.5:TP=-2.0:LRA=11:linear=true:"
        f"measured_I={ii}:measured_TP={tp}:measured_LRA={lra}:measured_thresh={th}:offset={off},"
        f"alimiter=limit=-1.8dB:attack=5:release=50:level=disabled"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-i", args.src,
        "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart", args.dst,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    st2 = measure_loudness(args.dst)
    fi, ftp = st2["input_i"], st2["input_tp"]
    sz = os.path.getsize(args.dst) / (1024 * 1024)
    print(f"FINAL MASTER: {args.dst} | {sz:.2f} MB | {fi} LUFS | TP {ftp} dB")

    vdir = args.verify_dir or os.path.join(os.path.dirname(os.path.abspath(args.dst)), "qc_final")
    os.makedirs(vdir, exist_ok=True)
    for idx, ts in enumerate(x.strip() for x in args.verify.split(",") if x.strip()):
        out_png = os.path.join(vdir, f"final_{idx}_at_{ts}s.png")
        subprocess.check_call([
            "ffmpeg", "-y", "-ss", ts, "-i", args.dst, "-frames:v", "1", out_png,
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Extracted verification frames -> {vdir}")


if __name__ == "__main__":
    main()
