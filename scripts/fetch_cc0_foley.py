#!/usr/bin/env python3
"""
fetch_cc0_foley.py — Fetch free CC0 real recorded physical Foley SFX from Openverse (Freesound).
Uses macOS system curl TLS, filters strictly for CC0 license, downloads audio, and computes onset/peak timestamps.

Usage:
  python3 scripts/fetch_cc0_foley.py --out-dir ./real_sfx
  python3 scripts/fetch_cc0_foley.py --out-dir ./real_sfx --queries '{"metal_latch":"metal click","valve":"air hiss"}'
"""
import argparse
import json
import os
import subprocess
import urllib.parse
import numpy as np

DEFAULT_QUERIES = {
    "metal_latch":     ("metal click", 0.15, 3.5),
    "blade_slide":     ("metal drawer slide mechanical", 0.4, 5.0),
    "hydraulic_valve": ("air hiss", 0.4, 5.0),
    "water_flow":      ("water pipe flow rushing", 1.2, 12.0),
    "kettle_steam":    ("boiling water", 1.5, 12.0),
    "gear_grind":      ("metal gear ratchet clank", 0.6, 8.0),
    "gear_ratchet":    ("ratchet", 0.3, 5.0),
    "heavy_slam":      ("metal slam", 0.3, 4.5),
    "electric_spark":  ("electric spark zap", 0.2, 3.5),
    "laser_powerup":   ("sci fi power up hum", 0.8, 7.0),
    "laser_beam":      ("laser", 0.3, 4.0),
    "deep_boom":       ("cinematic bass boom impact", 0.8, 6.0),
}


def analyze_audio(path):
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "24000", "-f", "f32le", "-"]
    )
    x = np.frombuffer(pcm, dtype=np.float32)
    dur = len(x) / 24000.0
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    idx = np.where(np.abs(x) > peak * 0.10)[0]
    onset = float(idx[0] / 24000.0) if len(idx) else 0.0
    pk_t = float(int(np.argmax(np.abs(x))) / 24000.0) if len(x) else 0.0
    return round(dur, 3), round(peak, 3), round(onset, 3), round(pk_t, 3)


def fetch_queries(out_dir, queries):
    os.makedirs(out_dir, exist_ok=True)
    mpath = os.path.join(out_dir, "manifest.json")
    manifest = json.load(open(mpath, encoding="utf-8")) if os.path.isfile(mpath) else {}

    for slug, spec in queries.items():
        q, min_d, max_d = spec if isinstance(spec, (list, tuple)) else (spec, 0.2, 8.0)
        params = urllib.parse.urlencode({"q": q, "license": "cc0", "page_size": 20})
        url = f"https://api.openverse.org/v1/audio/?{params}"
        try:
            raw_json = subprocess.check_output(
                ["curl", "-fsSL", "--max-time", "15", "-H", "User-Agent: VideoCoreFoley/1.0", url],
                stderr=subprocess.PIPE,
            ).decode("utf-8")
            data = json.loads(raw_json)
            picked = None
            for item in data.get("results", []):
                if (item.get("license") or "").lower() != "cc0" or not item.get("url"):
                    continue
                dur = (item.get("duration") or 0) / 1000.0
                if min_d <= dur <= max_d:
                    picked = item
                    break
            if not picked:
                for item in data.get("results", []):
                    if (item.get("license") or "").lower() == "cc0" and item.get("url"):
                        picked = item
                        break
            if not picked:
                print(f"MISS {slug}")
                continue
            aurl = picked["url"]
            ext = os.path.splitext(urllib.parse.urlparse(aurl).path)[1].lower()
            if ext not in (".mp3", ".wav", ".ogg", ".flac", ".m4a"):
                ext = ".mp3"
            dst = os.path.join(out_dir, f"{slug}{ext}")
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "25", "-H", "User-Agent: VideoCoreFoley/1.0", "-o", dst, aurl],
                check=True,
                stderr=subprocess.PIPE,
            )
            sz = os.path.getsize(dst)
            if sz < 2000:
                os.remove(dst)
                print(f"TINY {slug}")
                continue
            dur_s, peak, onset, pk_t = analyze_audio(dst)
            manifest[slug] = {
                "file": dst,
                "title": picked.get("title"),
                "creator": picked.get("creator"),
                "license": "cc0",
                "duration_s": dur_s,
                "onset_s": onset,
                "peak_s": pk_t,
                "peak": peak,
                "bytes": sz,
            }
            print(f"OK   {slug:16s} {sz/1024:6.1f} KB  dur={dur_s:5.2f}s onset={onset:4.2f}s  {(picked.get('title') or '')[:42]}")
        except Exception as exc:
            print(f"ERR  {slug}: {exc}")

    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"DONE: {len(manifest)} CC0 Foley sounds in {mpath}")
    return manifest


def main():
    ap = argparse.ArgumentParser(description="Fetch free CC0 real Foley SFX from Openverse.")
    ap.add_argument("--out-dir", required=True, help="Output folder for downloaded CC0 SFX")
    ap.add_argument("--queries", help="Optional JSON dict of {slug: query_or_[query,min_s,max_s]}")
    args = ap.parse_args()
    queries = json.loads(args.queries) if args.queries else DEFAULT_QUERIES
    fetch_queries(args.out_dir, queries)


if __name__ == "__main__":
    main()
