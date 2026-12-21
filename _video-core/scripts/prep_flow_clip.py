#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/prep_flow_clip.py
1. Normalize a downloaded Google Flow (Veo / Omni) MP4 clip into a deterministic,
   muted, HyperFrames-ready clip:
   - --profile feimao-3d  : 1920x1080, 30fps (16:9 horizontal, default fit=cover)
   - --profile feimao-bef : 1920x1440, 24fps (4:3 commercial, default fit=pad with
                            feathered pure-black edge melt to avoid horizontal seams
                            and prevent cropping 12.5% off left/right hardware edges)
2. Pre-render integrity gate (--verify-html <proj>/index.html):
   Verifies every <video> tag exists, has valid streams, duration >= data-duration
   (no frozen tail frames), consistent FPS, and reports Flow coverage & longest gap.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PROFILES = {
    "feimao-3d":  {"width": 1920, "height": 1080, "fps": 30, "fit": "cover"},
    "feimao-bef": {"width": 1920, "height": 1440, "fps": 24, "fit": "pad"},
}


def probe_video(path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    vstreams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    astreams = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if not vstreams:
        raise ValueError(f"输入文件不含有效视频流: {path}")
    vs = vstreams[0]
    dur = float(vs.get("duration") or data.get("format", {}).get("duration") or 0)
    fps_raw = vs.get("r_frame_rate", "0/1")
    try:
        num, den = fps_raw.split("/")
        fps_val = float(num) / max(1.0, float(den))
    except Exception:
        fps_val = 0.0
    return {
        "width": int(vs.get("width", 0)),
        "height": int(vs.get("height", 0)),
        "fps_raw": fps_raw,
        "fps": round(fps_val, 3),
        "duration": dur,
        "has_audio": bool(astreams),
    }


def make_seam_feather_mask(out_png: Path, canvas_w: int, canvas_h: int, content_h: int, feather_px: int = 56) -> None:
    """Create a fast RGBA PNG mask that melts padded top/bottom dark-studio borders into #000000."""
    from PIL import Image
    top_y = max(0, (canvas_h - content_h) // 2)
    bot_y = min(canvas_h, top_y + content_h)
    col = Image.new("RGBA", (1, canvas_h), (0, 0, 0, 0))
    px = col.load()
    for y in range(canvas_h):
        if y < top_y or y >= bot_y:
            px[0, y] = (0, 0, 0, 255)
        elif y < top_y + feather_px:
            u = (y - top_y) / max(1, feather_px)
            # Smooth cubic falloff from opaque black at border to transparent inside
            a = int(round(255 * ((1.0 - u) ** 2)))
            px[0, y] = (0, 0, 0, a)
        elif y >= bot_y - feather_px:
            u = (bot_y - 1 - y) / max(1, feather_px)
            a = int(round(255 * ((1.0 - u) ** 2)))
            px[0, y] = (0, 0, 0, a)
    mask = col.resize((canvas_w, canvas_h), resample=Image.NEAREST)
    mask.save(out_png)


def verify_html(html_path: Path, profile: str = "") -> int:
    html_path = html_path.expanduser().resolve()
    if not html_path.is_file():
        print(f"[ERROR] 找不到 index.html: {html_path}", file=sys.stderr)
        return 1

    proj = html_path.parent
    txt = html_path.read_text(encoding="utf-8", errors="ignore")

    m_root = re.search(
        r'data-composition-id="main"[^>]*data-duration="([^"]+)"[^>]*data-width="(\d+)"[^>]*data-height="(\d+)"',
        txt,
    )
    if not m_root:
        m_dur = re.search(r'data-duration="([^"]+)"', txt)
        m_wh = re.search(r'data-width="(\d+)"\s+data-height="(\d+)"', txt)
        total_dur = float(m_dur.group(1)) if m_dur else 0.0
        comp_w, comp_h = (int(m_wh.group(1)), int(m_wh.group(2))) if m_wh else (0, 0)
    else:
        total_dur = float(m_root.group(1))
        comp_w, comp_h = int(m_root.group(2)), int(m_root.group(3))

    expected_fps = PROFILES[profile]["fps"] if profile in PROFILES else (24 if comp_h == 1440 else (30 if comp_h == 1080 else 0))

    vtags = re.findall(r"<video\b[^>]*>", txt)
    if not vtags:
        print(f"[WARN] {html_path} 中未挂载任何 <video> Track 1 真运动短片。")
        return 1

    errors = []
    warnings = []
    windows = []
    seen_fps = set()

    for idx, tag in enumerate(vtags, 1):
        m_src = re.search(r'src="([^"]+)"', tag)
        m_st = re.search(r'data-start="([^"]+)"', tag)
        m_du = re.search(r'data-duration="([^"]+)"', tag)
        is_muted = bool(re.search(r"\bmuted\b", tag))

        src_rel = m_src.group(1) if m_src else ""
        st = float(m_st.group(1)) if m_st else 0.0
        du = float(m_du.group(1)) if m_du else 0.0

        if not src_rel:
            errors.append(f"#{idx} <video> 缺少 src")
            continue
        if any(tok in src_rel.lower() for tok in ("blender", "cycles", "d1")):
            errors.append(f"#{idx} 禁用旧工艺文件名: {src_rel}")

        fpath = (proj / src_rel).resolve()
        if not fpath.is_file() or fpath.stat().st_size == 0:
            errors.append(f"#{idx} 缺少视频文件: {src_rel}")
            continue

        try:
            info = probe_video(fpath)
        except Exception as e:
            errors.append(f"#{idx} 无法读取视频 {src_rel}: {e}")
            continue

        seen_fps.add(round(info["fps"]))
        if info["duration"] + 0.08 < du:
            errors.append(
                f"#{idx} {src_rel} 实际时长 {info['duration']:.2f}s < data-duration {du:.2f}s（会导致尾帧冻结）"
            )
        if expected_fps and abs(info["fps"] - expected_fps) > 0.5:
            errors.append(
                f"#{idx} {src_rel} 帧率 {info['fps']}fps 与工程目标 {expected_fps}fps 不一致"
            )
        if info["has_audio"]:
            warnings.append(f"#{idx} {src_rel} 含未剥离音轨，建议用 prep_flow_clip.py 静音重封装")
        if not is_muted:
            warnings.append(f"#{idx} {src_rel} <video> 标签缺少 muted 属性")
        if comp_w and comp_h and (info["width"] != comp_w or info["height"] != comp_h):
            warnings.append(
                f"#{idx} {src_rel} 分辨率 {info['width']}x{info['height']} 与工程 {comp_w}x{comp_h} 不同（需确认 CSS 适配无硬裁切）"
            )

        windows.append((st, st + du, src_rel))

    windows.sort()
    covered = 0.0
    max_gap = 0.0
    max_gap_span = (0.0, 0.0)
    prev_end = 0.5
    for st, en, src_rel in windows:
        covered += max(0.0, en - st)
        if st - prev_end > max_gap:
            max_gap = st - prev_end
            max_gap_span = (prev_end, st)
        if st < prev_end - 0.05:
            warnings.append(f"视频时间窗重叠: {src_rel} start={st:.2f}s < prev_end={prev_end:.2f}s")
        prev_end = max(prev_end, en)
    if total_dur > 0 and total_dur - prev_end > max_gap:
        max_gap = total_dur - prev_end
        max_gap_span = (prev_end, total_dur)

    pct = (covered / total_dur * 100.0) if total_dur > 0 else 0.0
    print(f"=== Flow Track 1 Verify: {proj.name} ===")
    print(f"Canvas: {comp_w}x{comp_h} | Target FPS: {expected_fps or '?'} | Clips: {len(vtags)} | Coverage: {covered:.1f}s / {total_dur:.1f}s ({pct:.1f}%)")
    print(f"Longest non-video gap: {max_gap:.1f}s ({max_gap_span[0]:.1f}s -> {max_gap_span[1]:.1f}s)")
    if len(seen_fps) > 1:
        warnings.append(f"工程内存在混杂帧率: {sorted(seen_fps)}")
    if pct < 30.0:
        warnings.append(f"Flow 真运动占比偏低 ({pct:.1f}% < 35%)，易出现长静止段与前后质感割裂")
    if max_gap > 22.0:
        warnings.append(f"存在超长非视频静停跨度 ({max_gap:.1f}s > 18-22s)，建议穿插 4-6s 真运动镜头")

    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in errors:
        print(f"  [ERROR] {e}")

    if errors:
        print(f"RESULT: FAIL ({len(errors)} errors, {len(warnings)} warnings)")
        return 1
    print(f"RESULT: PASS (0 errors, {len(warnings)} warnings)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Normalize Google Flow MP4 for HyperFrames Track 1 (16:9 30fps or 4:3 24fps) & verify index.html"
    )
    ap.add_argument("input", nargs="?", help="Source MP4 downloaded from Google Flow")
    ap.add_argument("--verify-html", default="", help="Verify all Track 1 <video> entries in project index.html and exit")
    ap.add_argument("--profile", choices=list(PROFILES.keys()), default="feimao-3d",
                    help="Target profile: feimao-3d (1920x1080 30fps cover) or feimao-bef (1920x1440 24fps pad)")
    ap.add_argument("--out", default="", help="Destination path inside project (e.g. $PROJECT/assets/clips/flow_01.mp4)")
    ap.add_argument("--fit", choices=["auto", "cover", "pad"], default="auto",
                    help="Aspect adaptation: auto (cover for 16:9, feathered black pad for 4:3), cover, or pad")
    ap.add_argument("--feather-px", type=int, default=56, help="Top/bottom black seam feather height in px when fit=pad (default 56)")
    ap.add_argument("--trim-start", type=float, default=0.0, help="Trim start seconds inside source clip (default 0)")
    ap.add_argument("--trim-end", type=float, default=0.0, help="Optional max output duration in seconds (0 = full clip)")
    ap.add_argument("--start", type=float, default=0.0, help="Timeline data-start in HyperFrames index.html (for snippet)")
    ap.add_argument("--width", type=int, default=0, help="Override output width")
    ap.add_argument("--height", type=int, default=0, help="Override output height")
    ap.add_argument("--fps", type=int, default=0, help="Override output fps")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--thumbs", default="", help="Optional output folder for start/mid/end QA PNGs")
    args = ap.parse_args()

    if args.verify_html:
        return verify_html(Path(args.verify_html), profile=args.profile if "--profile" in sys.argv else "")

    if not args.input or not args.out:
        ap.error("需要提供输入视频路径与 --out 输出路径（或使用 --verify-html 检查工程）")

    prof = PROFILES[args.profile]
    width = args.width or prof["width"]
    height = args.height or prof["height"]
    fps = args.fps or prof["fps"]
    fit = prof["fit"] if args.fit == "auto" else args.fit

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

    cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error"]
    if args.trim_start > 0:
        cmd += ["-ss", f"{args.trim_start:.3f}"]
    cmd += ["-i", str(src)]
    if args.trim_end > 0:
        cmd += ["-t", f"{args.trim_end:.3f}"]

    tmp_mask = None
    try:
        if fit == "pad" and (src_info["width"] / max(1, src_info["height"])) > (width / max(1, height)) + 0.02:
            # 16:9 -> 4:3 pure-black lossless melt (no left/right hardware cropping, soft seam feather)
            scaled_h = int(round(width * src_info["height"] / max(1, src_info["width"])))
            scaled_h = min(height, scaled_h - (scaled_h % 2))
            base_vf = (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,"
                f"fps={fps},setsar=1"
            )
            if args.feather_px > 0 and scaled_h < height:
                fd, tmp_name = tempfile.mkstemp(suffix=".png", prefix="flow_mask_")
                import os
                os.close(fd)
                tmp_mask = Path(tmp_name)
                make_seam_feather_mask(tmp_mask, width, height, scaled_h, feather_px=args.feather_px)
                cmd += [
                    "-loop", "1", "-i", str(tmp_mask),
                    "-filter_complex", f"[0:v]{base_vf}[bg];[bg][1:v]overlay=0:0:shortest=1[v]",
                    "-map", "[v]",
                ]
            else:
                cmd += ["-vf", base_vf]
        else:
            vf = (
                f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={width}:{height},fps={fps},setsar=1"
            )
            cmd += ["-vf", vf]

        cmd += [
            "-an",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", str(args.crf),
            "-pix_fmt", "yuv420p",
            "-g", str(max(12, fps // 2)),
            "-keyint_min", str(max(12, fps // 2)),
            "-movflags", "+faststart",
            str(dst),
        ]
        subprocess.check_call(cmd)
    finally:
        if tmp_mask and tmp_mask.exists():
            tmp_mask.unlink()

    out_info = probe_video(dst)
    print(f"[OK] Flow clip normalized ({args.profile}, fit={fit}): {dst}")
    print(f"     Source: {src_info['width']}x{src_info['height']} @ {src_info['fps']}fps ({src_info['duration']:.2f}s)")
    print(f"     Output: {out_info['width']}x{out_info['height']} @ {out_info['fps']}fps ({out_info['duration']:.2f}s, muted, yuv420p)")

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
