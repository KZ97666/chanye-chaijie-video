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
from pathlib import Path
from visual_rules import layout_risks, inspect_act, repeated, shape
from visual_check import audit
from feimao_review import production_errors, validate as validate_feimao

STATIC_EXEMPT = {"gsap.min.js", "three.min.js", "core.js", "core3d.js", "engine.js", "cinema-webgl.js", "cinema-v8.js", "audio_env.js", "captions.js", "bgm_beats.js"}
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
FEIMAO_BAD_LABELS = ["产业快拆", "60秒拆解", "60S", "· 产业拆解", "· 产业快拆", "深度拆解"]
PANGHU_CROSS_BLEED = ["半只肥猫", "逻辑黑箱", "不声不响的卡点", "排雷三问"]
FEIMAO_3D_CROSS_BLEED = ["逻辑黑箱", "罗辑黑箱", "胖虎的花房"]
LUOJI_CROSS_BLEED = ["半只肥猫", "胖虎的花房", "罗辑黑箱"]
COMPLIANCE_FORBIDDEN = ["A股", "股票代码", "推荐买入", "目标价", "调研纪要", "公告显示", "报告期内", "据公开资料", "投资者关系活动记录表"]
AI_SLOP_FORBIDDEN = ["怎么盯", "接着看三件事", "底层逻辑", "本文将", "关注我", "带你看懂", "原作者认为"]
SELF_OUTRO_FORBIDDEN = ["我们下期见", "感谢观看"]
NEON_STROKE_RE = re.compile(r"#(?:ff00ff|ff00aa|ff0088|00ffff|00ff00)\b", re.I)
WEIGHT_BLOAT_RE = re.compile(r"\bweight\s*:\s*(?:800|900)\b")
RAW_SYMBOL_RE = re.compile(r"(?:(?<![\d/])\d{1,2}/\d{1,2}(?![\d/])|[<>≥≤])")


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
        txt = Path(fp).read_text(encoding="utf-8")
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
            if profile=="feimao-3d":
                if re.search(r'\b(?:drawPhoto|renderPhoto|drawFlareCut|drawLaserScan)\s*\(',txt):
                    errors.append(f"[STUDIO] {base} 禁旧照片动效，使用固定 drawPlate 与独立运动源")
                txt=re.sub(r"\bdrawPlate\s*\(", "drawPhoto(",txt)
            issues, cautions = inspect_act(txt, base)
            if profile=="feimao-3d":
                errors.extend(c for c in cautions if c.startswith("[STILL_REVIEW]"))
            errors.extend(issues)
            warnings.extend(cautions)
        if is_black_studio and base.startswith("act") and base.endswith(".js"):
            if profile in ("heixiang-bef", "feimao-bef") and LOW_POLY_3D_RE.search(txt):
                warnings.append(f"[MODEL_REVIEW] {base}: 核对部件层次、材质、接触和运动，几何体名称不能判断质感")
            elif LOW_POLY_3D_RE.search(txt):
                errors.append(f"[ANTI_LOWPOLY] {base}: forbidden low-poly Three.js geometry inside black-studio photoreal cinema project")
            big_boxes = [
                (int(m.group(1)), int(m.group(2)))
                for m in BIG_BOX_RECT_RE.finditer(txt)
                if int(m.group(1)) >= 260 and int(m.group(2)) >= 120
            ]
            if len(big_boxes) >= 4:
                errors.append(f"[ANTI_PPT] {base}: {len(big_boxes)} large fillRoundRect boxes detected (>=4) — forbidden PPT card grid!")
            elif len(big_boxes) >= 2:
                warnings.append(f"[ANTI_PPT_WARN] {base}: {len(big_boxes)} large fillRoundRect boxes detected — verify not slipping back into boxed PPT cards")
        if base.startswith("act") and base.endswith(".js"):
            if NEON_STROKE_RE.search(txt):
                errors.append(f"[NEON_REDLINE] {base}: forbidden high-saturation neon pink/cyan/green stroke/fill")
            if profile in ("feimao-3d", "feimao-bef"):
                if WEIGHT_BLOAT_RE.search(txt):
                    errors.append(f"[TITLE_BLOAT] {base}: forbidden 800/900 font-weight in act (use 600 Semibold for titles, 500 Medium for labels, max 700 for >=110px hero numbers)")
                for phrase in SELF_OUTRO_FORBIDDEN:
                    if phrase in txt:
                        errors.append(f"[SELF_MADE_OUTRO] {base}: forbidden self-made outro phrase '{phrase}' — Feimao uses locked unified 4s IP outro")
        if base == "captions.html" and re.search(r"font-weight:\s*(?:800|900)", txt):
            errors.append(f"[SUBTITLE_BLOAT] {base}: forbidden 800/900 bloated subtitle weight (use 400 Regular for 16:9 cinema or 500 Medium)")
        for w in COMPLIANCE_FORBIDDEN:
            if w in txt:
                errors.append(f"[COMPLIANCE_REDLINE] {base}: forbidden compliance/finance/backstage term '{w}'")
        for w in AI_SLOP_FORBIDDEN:
            if w in txt:
                errors.append(f"[AI_SLOP] {base}: forbidden AI-guide/template phrase '{w}'")
        if profile == "panghu":
            for w in PANGHU_CROSS_BLEED:
                if w in txt:
                    errors.append(f"[CROSS_BLEED] {base}: forbidden A-account term '{w}'")
        elif profile in ("feimao-3d", "feimao-bef"):
            for w in FEIMAO_3D_CROSS_BLEED + FEIMAO_BAD_LABELS:
                if w in txt:
                    errors.append(f"[CROSS_BLEED] {base}: forbidden non-Feimao3D term '{w}'")
        else:
            for w in FEIMAO_BAD_LABELS + LUOJI_CROSS_BLEED:
                if w in txt:
                    errors.append(f"[BAD_LABEL] {base}: forbidden label/cross-bleed '{w}'")
    if profile == "feimao-3d" and is_black_studio and not has_locked_outro_ref:
        errors.append("[OUTRO_MISSING] black-studio-cinema project missing unified locked 4s Feimao IP outro (feimao_outro_4s.mp4 / renderLockedOutro)")
    if profile == "feimao-bef":
        outro_4x3 = Path.home() / ".gemini/config/skills/_video-core/brands/feimao/feimao_outro_4s_4x3_24fps.mp4"
        if not outro_4x3.is_file():
            errors.append(f"[OUTRO_MISSING] feimao-bef missing unified 4s 4:3 outro master: {outro_4x3}")
    if profile in ("heixiang-bef", "feimao-bef"):
        warnings.extend(f"[{k}] {v}" for k,v in layout_risks(proj).items())
    if repeated(shape(proj)):
        warnings.append("[SAME_ACT] 连续三幕结构重复，成片须复核")
    if profile=="feimao-3d":
        index=Path(proj)/"index.html"
        if index.is_file():
            idx_txt = index.read_text(encoding="utf-8")
            if "04-ambiment" in idx_txt:
                errors.append("[BGM] 硬件片禁用 04-ambiment")
            m_cov = re.search(r'id="cover"[^>]*data-duration="([0-9.]+)"', idx_txt)
            if not m_cov:
                errors.append("[COVER_MISSING] index.html 缺少第 0 帧内置封面 clip")
            elif float(m_cov.group(1)) > 0.65:
                errors.append(f"[COVER_TOO_LONG] 内置封面时长 {m_cov.group(1)}s > 0.65s，严禁吃掉黄金 3 秒")
    # Mobile subtitle quality & compliance checks on captions.js
    cap_js = Path(proj) / "assets" / "captions.js"
    if cap_js.is_file():
        raw_cap = cap_js.read_text(encoding="utf-8")
        m_arr = re.search(r"window\.__CAPTIONS\s*=\s*(\[.*\])", raw_cap, re.S)
        if m_arr:
            try:
                rows = json.loads(m_arr.group(1).rstrip(";"))
                max_len = 16 if profile in ("feimao-3d", "feimao-bef", "heixiang-bef") else 15
                tl_path = Path(proj) / "assets" / "audio" / "timeline.json"
                content_end = None
                if tl_path.is_file():
                    content_end = float(json.loads(tl_path.read_text(encoding="utf-8")).get("total_duration", 0))
                for a, b, htxt in rows:
                    plain = re.sub(r"<[^>]+>", "", str(htxt)).strip()
                    if len(plain) > max_len:
                        errors.append(f"[SUBTITLE_MOBILE_LEN] {a:.2f}s 字幕超手机单行字数 ({len(plain)}>{max_len}): {plain}")
                    if RAW_SYMBOL_RE.search(plain):
                        errors.append(f"[PRONUNCIATION_SYMBOL] {a:.2f}s 字幕含未口语化符号: {plain}")
                    for w in COMPLIANCE_FORBIDDEN:
                        if w in plain:
                            errors.append(f"[COMPLIANCE_REDLINE] {a:.2f}s 字幕命中合规禁词 '{w}': {plain}")
                    if content_end and profile in ("feimao-3d", "feimao-bef") and b > content_end + 0.15:
                        errors.append(f"[OUTRO_CAPTION_BLEED] {a:.2f}-{b:.2f}s 字幕侵入 4 秒锁定片尾区 (正文结束 {content_end:.2f}s)")
            except Exception:
                pass
    if profile in ("feimao-3d", "feimao-bef"):
        errors.extend(production_errors(proj))
    return errors, warnings


LOCAL_BENIGN_LINT_CODES = {"font_face_local_only"}


def run_hf_check(proj: str):
    p = subprocess.run(["hyperframes", "check", proj, "--json"], capture_output=True, text=True)
    out = p.stdout
    i = out.find("{")
    if i < 0:
        return {"ok": False, "raw": out + p.stderr}
    data = json.loads(out[i:])
    lint = data.get("lint", {})
    findings = lint.get("findings", [])
    real_findings = [f for f in findings if f.get("code") not in LOCAL_BENIGN_LINT_CODES]
    ignored_count = len(findings) - len(real_findings)
    real_errors = sum(1 for f in real_findings if f.get("severity") == "error")
    real_warnings = sum(1 for f in real_findings if f.get("severity") == "warning")
    return {
        "lint_errors": real_errors if findings else lint.get("errorCount", 0),
        "lint_warnings": real_warnings if findings else lint.get("warningCount", 0),
        "ignored_local_warnings": ignored_count,
        "browser_skipped": data.get("browserSkipped", False),
        "findings": real_findings,
    }


def compute_sample_times(proj: str, max_frames: int = 10):
    tl_path = os.path.join(proj, "assets", "audio", "timeline.json")
    times = [0.20]
    if os.path.exists(tl_path):
        tl = json.loads(Path(tl_path).read_text(encoding="utf-8"))
        p = Path(proj)
        if (tl.get("profile") in ("heixiang-bef", "feimao-bef") and (p/"director.json").is_file()
                and (p/"review.json").is_file() and not (p/"revision.json").exists()):
            review = json.loads((p/"review.json").read_text())
            length = tl["total_duration"]
            last = max(0, round(length - .05, 3))
            points = [0, last] + [r["answers"]["main"] for r in review if "main" in r["answers"]]
            cues = [r["cue"] for r in review]
            if cues:
                for t in (.5, length*.25, length*.50, length*.75, length*.90):
                    points.append(min(cues, key=lambda x: abs(x-t)))
            for kind in ("compare", "flow", "stack", "custom"):
                points.extend([r["frames"][-1] for r in review if r.get("scene")==kind][:1])
            points.extend(t for r in review for t in r.get("answers",{}).values())
            return sorted(list(dict.fromkeys(t for t in points+cues if 0 <= t < length))[:max_frames])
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
        dur = 60.0
        idx_html = os.path.join(proj, "index.html")
        if os.path.exists(idx_html):
            m = re.search(r'data-duration="([0-9.]+)"', Path(idx_html).read_text(encoding="utf-8"))
            if m:
                dur = max(1.0, float(m.group(1)))
        times = [0.2] + [round(dur * k / 5.0, 2) for k in range(1, 5)] + [max(0.5, round(dur - 0.5, 2))]
    return sorted(set(times))[:max_frames]


def measure_loudness(mp4, target=-2.0):
    import math
    p = subprocess.run([
        "ffmpeg", "-nostdin", "-nostats", "-i", str(mp4), "-map", "0:a:0",
        "-af", f"loudnorm=I=-15:TP={target}:LRA=11:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True)
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p.stderr)
    if p.returncode or not m:
        raise ValueError("没有可测的音轨")
    j = json.loads(m.group())
    fields = ["input_i","input_tp","input_lra","input_thresh","target_offset"]
    if not all(math.isfinite(float(j[k])) for k in fields):
        raise ValueError("静音或响度不可测，保留原文件")
    return j


def master(mp4, profile, auto):
    import tempfile
    limit = -1.5 if profile.startswith("feimao-3d") else -1.0
    def acceptable(stats):
        print(f"[实测] {stats['input_i']} LUFS | {stats['input_tp']} dBTP")
        return -16.5 <= float(stats['input_i']) <= -14.5 and float(stats['input_tp']) <= limit
    stats = measure_loudness(mp4)
    if acceptable(stats):
        return
    if not auto:
        print("[复核] 超出目标范围，原声未变")
        return
    # Only the newly rendered candidate is eligible. Never replace on failed recheck.
    with tempfile.TemporaryDirectory(dir=Path(mp4).parent) as wd:
        tmp = Path(wd)/"master.mp4"
        effect = ("loudnorm=I=-15:TP=-2:LRA=11:linear=true:measured_I={input_i}:"
                  "measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:"
                  "offset={target_offset}").format(**stats)
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(mp4),"-map","0","-c","copy",
                        "-af",effect,"-ar","48000","-c:a","aac","-b:a","192k",
                        "-movflags","+faststart",str(tmp)],check=True)
        if not acceptable(measure_loudness(tmp)):
            raise ValueError("校准后响度或真峰值仍不合格，保留原渲染，须重混")
        os.replace(tmp, mp4)
        print("[完成] 母带复测符合本账号响度目标")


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


def print_owner_audit_gate(stage: str):
    print("\n" + "=" * 72)
    print(f"[AUDIT GATE · 执行审核层未放行 | 当前仅完成: {stage}]")
    print("  自动质检全过 / BGM 压低 / 响度达标 ≠ 达到公开发布水准！")
    print("  请把账号当成你自己的，拿负面清单对照原尺寸帧与完整成片逐项一票否决：")
    print("  1) 第一眼观感：是否仍有『PPT 套黑底』工程感？")
    print("  2) 构图重心：主角是否一眼抓住、无漂浮/偏小/死黑失衡？")
    print("  3) 镜头调度：是否有景别推进与视线承接，而非一幕一页翻幻灯片？")
    print("  4) 号主裁决：站在自己角度会点发布吗？不会 → 判 REWORK 或 HOLD，严禁硬交。")
    print("=" * 72)


def main():
    ap = argparse.ArgumentParser(description="Verify, snapshot, render, and audit video project")
    ap.add_argument("proj", help="Project directory")
    ap.add_argument("--profile", choices=["feimao-full", "feimao-short", "feimao-3d", "feimao-bef", "panghu", "heixiang-bef"], default="feimao-short")
    ap.add_argument("--snapshot", action="store_true", help="Generate multi-frame contact-sheet.jpg (+ elements.json)")
    ap.add_argument("--keyframes", action="store_true", help="Generate canvas/WebGL ghost onion-skin motion sheet")
    ap.add_argument("--kf-range", default="", help="Optional 'start,end' seconds for --keyframes (default: auto mid-act window)")
    ap.add_argument("--render", default="", help="Render 30fps MP4 to this path")
    ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--workers", type=int, default=0, help="HyperFrames render workers (0 = auto-selected optimal)")
    ap.add_argument("--auto-master", action="store_true", help="Auto-apply loudnorm -15 LUFS if out of range")
    args = ap.parse_args()
    bef = args.profile in ("heixiang-bef", "feimao-bef")
    if args.fps is None:
        args.fps = 24 if bef else 30
    if bef and args.fps != 24:
        ap.error("BEF 底片使用 24 fps")
    if (Path(args.proj)/"visual-plan.json").is_file() and args.profile!="feimao-3d":
        plan=json.loads((Path(args.proj)/"visual-plan.json").read_text())
        if "pilots" in plan and "references" in plan and "cover" in plan:
            ap.error("检测到六期横版制作单，使用 --profile feimao-3d，禁止切换账号跳过审片")
    if args.profile=="feimao-3d" and args.render:
        if args.fps!=30:
            ap.error("半只肥猫横版要求 30 fps")
        failures=validate_feimao(args.proj,require=True)
        if failures:
            ap.error("\n".join(failures))
    if args.render and Path(args.render).exists():
        ap.error("禁止覆盖已有视频，请另存候选底片")
    if (Path(args.proj)/"revision.json").exists() and args.render and (args.auto_master or not bef):
        ap.error("局部修改保留原声，请使用 BEF 预设，关闭 --auto-master")

    tl = Path(args.proj)/"assets/audio/timeline.json"
    if tl.exists():
        data = json.loads(tl.read_text(encoding="utf-8"))
        if data.get("profile",args.profile) != args.profile:
            ap.error("声音时间轴与质检账号不匹配")
        if args.render and data.get("mock") and not bef:
            ap.error("静音试排请用 --snapshot 或预览，不得作发行母带")
    if bef and (Path(args.proj)/"director.json").exists() and not (Path(args.proj)/"revision.json").exists():
        cli = Path(__file__).resolve().parents[2]/"scripts/bef.py"
        subprocess.run([sys.executable, cli, "story", args.proj, "--verify"], check=True)
    from director import captions, check_rows
    subs = Path(args.proj)/"captions.srt"
    if bef and not subs.exists() and (Path(args.proj)/"director.json").exists():
        subs = Path(args.proj)/"director.srt"
    if not bef or not subs.exists():
        subs = Path(args.proj)/"assets/captions.js"
    if subs.exists():
        for reason,a,b,s in check_rows(captions(subs)):
            print(f"[字幕复查] {a:.3f}–{b:.3f} {reason} {s}")
    errs, warns = run_static_guard(args.proj, args.profile)
    for w in warns:
        print(f"  [WARN] {w}")
    if errs:
        print("STATIC GUARD FAILED:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print("[PASS] 源码初筛完成。尚未验证成片动作及跨片版式。")

    chk = run_hf_check(args.proj)
    if chk.get("lint_errors", 1) > 0 or chk.get("lint_warnings", 0) > 0:
        print("HYPERFRAMES LINT ISSUES:", json.dumps(chk, ensure_ascii=False, indent=2))
        sys.exit(1)
    ign = chk.get("ignored_local_warnings", 0)
    ign_note = f", ignored_local_font_warn={ign}" if ign else ""
    print(f"[PASS] HyperFrames lint: 0 errors, 0 warnings{ign_note} (browserSkipped={chk.get('browser_skipped')})")

    if args.snapshot:
        pts = compute_sample_times(args.proj)
        at_arg = ",".join(str(x) for x in pts)
        out_dir = os.path.join(args.proj, "snapshots")
        os.makedirs(out_dir, exist_ok=True)
        elems_json = os.path.join(out_dir, "elements.json")
        subprocess.check_call([
            "hyperframes", "snapshot", args.proj, "--at", at_arg, "--out", out_dir, "--elements", elems_json
        ])
        print(f"[PASS] Snapshots generated ({len(pts)} frames): {os.path.join(out_dir, 'contact-sheet.jpg')} | elements: {elems_json}")

    if args.keyframes:
        out_dir = os.path.join(args.proj, "snapshots")
        os.makedirs(out_dir, exist_ok=True)
        kf_png = os.path.join(out_dir, "keyframes-ghost.png")
        if args.kf_range and "," in args.kf_range:
            kf_from, kf_to = [x.strip() for x in args.kf_range.split(",", 1)]
        else:
            pts = compute_sample_times(args.proj)
            mid = pts[len(pts) // 2] if len(pts) > 2 else 3.0
            kf_from, kf_to = f"{max(0.8, mid - 2.0):.2f}", f"{mid + 2.0:.2f}"
        subprocess.check_call([
            "hyperframes", "keyframes", args.proj, "--shot", kf_png, "--ghost",
            "--from", kf_from, "--to", kf_to, "--samples", "9"
        ])
        print(f"[PASS] Ghost onion-skin keyframes ({kf_from}s-{kf_to}s): {kf_png}")

    if args.render:
        is_gpu_heavy = os.path.exists(os.path.join(args.proj, "assets", "cinema-webgl.js")) or \
                       os.path.exists(os.path.join(args.proj, "assets", "core3d.js"))
        workers = args.workers if args.workers > 0 else (2 if is_gpu_heavy else 3)
        render_cmd = ["hyperframes", "render", args.proj, "-o", args.render, "--fps", str(args.fps), "--workers", str(workers)]
        print(f"[INFO] Rendering with HyperFrames v0.10+ (--workers {workers}, gpu_heavy={is_gpu_heavy})")
        subprocess.check_call(render_cmd)
        w, h, fps_s, dur = probe_video(args.render)
        print(f"[INFO] Rendered: {args.render} | {w}x{h} @ {fps_s} | {dur:.2f}s")
        if args.profile=="feimao-3d":
            expected=json.loads((Path(args.proj)/"visual-plan.json").read_text())["frames"]
            if (w,h)!=(1920,1080) or fps_s!="30/1" or abs(float(dur)*30-expected)>1:
                sys.exit("尺寸或帧数与审片版不一致")
        if not (bef and tl.exists() and data.get("mock")):
            try:
                master(args.render,args.profile,args.auto_master)
            except ValueError as e:
                sys.exit(str(e))
        cover_png = str(Path(args.render).with_suffix(".preview.png") if bef
                        else Path(args.render).parent/"cover.png")
        subprocess.check_call([
            "ffmpeg", "-y", "-ss", "0", "-i", args.render, "-frames:v", "1", cover_png
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if args.profile=="feimao-3d":
            from PIL import Image
            with Image.open(cover_png) as image:
                image.crop((555,0,1365,1080)).save(Path(cover_png).with_name("cover-3x4.png"))
        print(f"[PASS] Cover exported: {cover_png}")
        if bef:
            print("[底片] 仅供合成。正式出片由 bef.py render 检查合成后的画面。")
        else:
            try:
                audit(args.render, args.proj, args.profile, record=True)
            except (ValueError, OSError) as exc:
                sys.exit(str(exc))
        print_owner_audit_gate("成片渲染与机器质检")
    elif args.snapshot or args.keyframes:
        print_owner_audit_gate("样镜抽帧与源码/Lint 初筛")


if __name__ == "__main__":
    main()
