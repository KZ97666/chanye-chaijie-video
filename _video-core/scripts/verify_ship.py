#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/verify_ship.py
One-command guardrail check + HyperFrames lint + snapshot contact sheet +
30fps render + loudness auto-mastering + cover.png export.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

STATIC_EXEMPT = {"gsap.min.js", "three.min.js", "core.js", "core3d.js", "engine.js", "cinema-webgl.js", "cinema-v8.js", "audio_env.js", "captions.js"}
LOW_POLY_3D_RE = re.compile(r"\bTHREE\.(?:BoxGeometry|CylinderGeometry|TorusGeometry|SphereGeometry|ConeGeometry)\b")
BIG_BOX_RECT_RE = re.compile(r"fillRoundRect\s*\([^,]+,[^,]+,[^,]+,\s*(\d{3,4})\s*,\s*(\d{3,4})")
BAD_RUNTIME_RE = [
    (re.compile(r"\bMath\.random\s*\("), "Math.random() breaks determinism"),
    (re.compile(r"\bDate\.now\s*\("), "Date.now() breaks determinism"),
    (re.compile(r"\brequestAnimationFrame\s*\("), "requestAnimationFrame() forbidden in HyperFrames"),
    (re.compile(r"repeat\s*:\s*-1"), "GSAP repeat:-1 hangs headless render"),
    (re.compile(r"<(?:script|link)[^>]+https?://", re.I), "External CDN URL forbidden"),
    (re.compile(r"shadowBlur\s*=\s*0\s*;(?![^\n]{0,100}shadowColor\s*=\s*[\"']transparent[\"'])"),
     "Canvas shadowBlur=0 without resetting shadowOffsetX/Y=0 and shadowColor='transparent' causes text ghosting"),
]
FEIMAO_BAD_LABELS = ["产业快拆", "60秒拆解", "· 产业拆解", "· 产业快拆"]
PANGHU_CROSS_BLEED = ["半只肥猫", "逻辑黑箱", "不声不响的卡点", "排雷三问"]
FEIMAO_3D_CROSS_BLEED = ["逻辑黑箱", "罗辑黑箱", "胖虎的花房"]
LUOJI_CROSS_BLEED = ["半只肥猫", "胖虎的花房", "罗辑黑箱"]


def run_static_guard(proj: str, profile: str, max_lines: int = 260):
    errors = []
    warnings = []
    files = glob.glob(os.path.join(proj, "*.html")) + \
            glob.glob(os.path.join(proj, "compositions", "*.html")) + \
            glob.glob(os.path.join(proj, "assets", "*.js"))
    is_black_studio = os.path.exists(os.path.join(proj, "assets", "cinema-webgl.js"))
    has_locked_outro_ref = False
    for fp in sorted(files):
        base = os.path.basename(fp)
        txt = open(fp, encoding="utf-8").read()
        if "renderLockedOutro" in txt or "feimao_outro" in txt or "emblem_b_wafer_master" in txt:
            has_locked_outro_ref = True
        if base in STATIC_EXEMPT:
            continue
        n_lines = txt.count("\n") + 1
        if n_lines > max_lines:
            errors.append(f"[LINE_LIMIT] {base}: {n_lines} lines > {max_lines} (split into smaller acts!)")
        for rx, msg in BAD_RUNTIME_RE:
            if rx.search(txt):
                errors.append(f"[RUNTIME] {base}: {msg}")
        if base.startswith("act") and base.endswith(".js"):
            photo_calls = len(re.findall(r"\b(?:drawPhoto|drawImage)\s*\(", txt))
            kinetic_calls = len(re.findall(
                r"\b(?:drawParticleStream|drawPulsePath|drawGlowBar|drawOdometer|drawLoupe|drawShockwave|drawStamp|drawDiagonalSplit|drawWarmDossierCard|drawTrackLaps|drawRackMatrixExpand|drawDetourMap|drawHostBlade|beginPath|lineTo|arc|quadraticCurveTo|bezierCurveTo|stroke)\s*\(",
                txt,
            ))
            if photo_calls >= 2 and kinetic_calls < photo_calls:
                errors.append(
                    f"[NO_STATIC_PAN_PPT] {base}: {photo_calls} bitmap draw calls with only {kinetic_calls} kinetic/procedural motion calls — 严禁使用静态图片/位图位移冒充视频！"
                )
        if is_black_studio and base.startswith("act") and base.endswith(".js"):
            if LOW_POLY_3D_RE.search(txt):
                errors.append(f"[ANTI_LOWPOLY] {base}: forbidden low-poly Three.js geometry inside black-studio photoreal cinema project")
            big_boxes = [
                (int(m.group(1)), int(m.group(2)))
                for m in BIG_BOX_RECT_RE.finditer(txt)
                if int(m.group(1)) >= 260 and int(m.group(2)) >= 120
            ]
            if len(big_boxes) >= 6:
                errors.append(f"[ANTI_PPT] {base}: {len(big_boxes)} large fillRoundRect boxes detected (>=6) — refactor boxed PPT cards into frameless split/scrim/glow-bar visuals")
            elif len(big_boxes) >= 3:
                warnings.append(f"[ANTI_PPT_WARN] {base}: {len(big_boxes)} large fillRoundRect boxes detected — verify not slipping back into boxed PPT cards")
        if profile == "panghu":
            for w in PANGHU_CROSS_BLEED:
                if w in txt:
                    errors.append(f"[CROSS_BLEED] {base}: forbidden A-account term '{w}'")
        elif profile in ("feimao-3d", "feimao-3d-h3"):
            for w in FEIMAO_3D_CROSS_BLEED + FEIMAO_BAD_LABELS:
                if w in txt:
                    errors.append(f"[CROSS_BLEED] {base}: forbidden non-Feimao3D term '{w}'")
        else:
            for w in FEIMAO_BAD_LABELS + LUOJI_CROSS_BLEED:
                if w in txt:
                    errors.append(f"[BAD_LABEL] {base}: forbidden label/cross-bleed '{w}'")
    if profile in ("feimao-3d", "feimao-3d-h3") and is_black_studio and not has_locked_outro_ref:
        warnings.append("[OUTRO_WARN] black-studio-cinema project missing locked 4s Feimao silicon-wafer outro (renderLockedOutro / emblem_b_wafer_master.jpg)")
    return errors, warnings


def run_hf_check(proj: str):
    p = subprocess.run(["hyperframes", "check", proj, "--json"], capture_output=True, text=True)
    out = p.stdout
    i = out.find("{")
    if i < 0:
        return {"ok": False, "raw": out + p.stderr}
    data = json.loads(out[i:])
    lint = data.get("lint", {})
    return {
        "lint_errors": lint.get("errorCount", 0),
        "lint_warnings": lint.get("warningCount", 0),
        "browser_skipped": data.get("browserSkipped", False),
        "findings": lint.get("findings", []),
    }


def compute_sample_times(proj: str, max_frames: int = 10):
    tl_path = os.path.join(proj, "assets", "audio", "timeline.json")
    times = [0.20]
    if os.path.exists(tl_path):
        tl = json.load(open(tl_path, encoding="utf-8"))
        acts = tl.get("suggested_acts") or []
        if len(acts) <= max_frames - 1:
            for a in acts:
                times.append(round((a["start"] + a["end"]) / 2.0, 2))
        else:
            step = len(acts) / (max_frames - 1)
            for k in range(max_frames - 1):
                a = acts[min(len(acts) - 1, int(k * step))]
                times.append(round((a["start"] + a["end"]) / 2.0, 2))
        times.append(max(0.5, round(tl["total_duration"] - 0.8, 2)))
    else:
        times = [0.2, 5.0, 15.0, 30.0, 45.0, 55.0]
    return sorted(set(times))[:max_frames]


def measure_loudness(mp4: str):
    p = subprocess.run([
        "ffmpeg", "-i", mp4, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True)
    m = re.search(r"\{[\s\S]*?\"input_i\"[\s\S]*?\}", p.stderr)
    if not m:
        return None
    j = json.loads(m.group(0))
    return float(j["input_i"]), float(j["input_tp"])


def probe_video(mp4: str):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
        "-of", "json", mp4
    ]).decode()
    j = json.loads(out)
    st = j["streams"][0]
    dur = float(j["format"]["duration"])
    return st["width"], st["height"], st["r_frame_rate"], dur


def main():
    ap = argparse.ArgumentParser(description="Verify, snapshot, render, and audit video project")
    ap.add_argument("proj", help="Project directory")
    ap.add_argument("--profile", choices=["heixiang-bef", "feimao-full", "feimao-short", "feimao-3d", "feimao-3d-h3", "panghu"], default="feimao-short")
    ap.add_argument("--snapshot", action="store_true", help="Generate multi-frame contact-sheet.jpg")
    ap.add_argument("--render", default="", help="Render 30fps MP4 to this path")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--auto-master", action="store_true", help="Auto-apply loudnorm -15 LUFS if out of range")
    args = ap.parse_args()

    errs, warns = run_static_guard(args.proj, args.profile)
    for w in warns:
        print(f"  [WARN] {w}")
    if errs:
        print("STATIC GUARD FAILED:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print("[PASS] Static guard: all files <=260 lines, deterministic, zero bad labels, anti-PPT & anti-lowpoly clean")

    chk = run_hf_check(args.proj)
    if chk.get("lint_errors", 1) > 0 or chk.get("lint_warnings", 0) > 0:
        print("HYPERFRAMES LINT ISSUES:", json.dumps(chk, ensure_ascii=False, indent=2))
        sys.exit(1)
    print(f"[PASS] HyperFrames lint: 0 errors, 0 warnings (browserSkipped={chk.get('browser_skipped')})")

    if args.snapshot:
        pts = compute_sample_times(args.proj)
        at_arg = ",".join(str(x) for x in pts)
        out_dir = os.path.join(args.proj, "snapshots")
        subprocess.check_call(["hyperframes", "snapshot", args.proj, "--at", at_arg, "--out", out_dir])
        print(f"[PASS] Snapshots generated ({len(pts)} frames): {os.path.join(out_dir, 'contact-sheet.jpg')}")

    if args.render:
        subprocess.check_call(["hyperframes", "render", args.proj, "-o", args.render, "--fps", str(args.fps)])
        w, h, fps_s, dur = probe_video(args.render)
        print(f"[INFO] Rendered: {args.render} | {w}x{h} @ {fps_s} | {dur:.2f}s")
        loud = measure_loudness(args.render)
        if loud:
            lufs, tp = loud
            print(f"[INFO] Loudness: {lufs:.2f} LUFS | TP {tp:.2f} dBTP")
            if args.auto_master and not (-16.5 <= lufs <= -14.5 and tp <= -1.0):
                tmp = args.render + ".master.mp4"
                subprocess.check_call([
                    "ffmpeg", "-y", "-i", args.render, "-c:v", "copy",
                    "-af", "loudnorm=I=-15.0:TP=-1.5:LRA=11", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                os.replace(tmp, args.render)
                lufs2, tp2 = measure_loudness(args.render) or (0, 0)
                print(f"[PASS] Auto-mastered: {lufs2:.2f} LUFS | TP {tp2:.2f} dBTP")
        cover_png = os.path.join(os.path.dirname(os.path.abspath(args.render)), "cover.png")
        subprocess.check_call([
            "ffmpeg", "-y", "-ss", "0.08", "-i", args.render, "-frames:v", "1", cover_png
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[PASS] Cover exported: {cover_png}")


if __name__ == "__main__":
    main()
