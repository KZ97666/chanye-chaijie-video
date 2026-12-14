#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/hf_toolkit.py
Unified wrapper for HyperFrames v0.10.43 P1 capabilities across all 3 accounts:
  - measure      : Quantify viral reference MP4 pacing/cuts/events (逻辑黑箱 关 0 跟拍卡)
  - beats        : Extract BGM beat grid into bgm_beats.json + assets/bgm_beats.js (全账号)
  - add-overlay  : Install a Registry block and mount it into assets/overlays.json (半只肥猫 / 逻辑黑箱)
  - lottie-slot  : Mount a deterministic dotLottie character layer via window.__hfLottie (胖虎的花房)
  - host-cutout  : Local AI background removal for private host footage/portraits (半只肥猫)
  - compare      : Multi-variant side-by-side comparison sheet (全账号封面/开场横评)
  - keyframes    : Canvas/WebGL ghost onion-skin motion verification sheet (全账号红队质检)
"""
import argparse
import glob
import json
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path


def parse_json_stdout(text: str):
    idx = text.find("{")
    if idx < 0:
        idx = text.find("[")
    if idx < 0:
        raise ValueError(f"Expected JSON output from hyperframes, got:\n{text[:500]}")
    return json.loads(text[idx:])


def run_hf_json(args: list, cwd: str = None):
    p = subprocess.run(["hyperframes"] + args, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"hyperframes {' '.join(args)} failed:\n{p.stderr or p.stdout}")
    return parse_json_stdout(p.stdout)


def cmd_measure(args):
    video = os.path.abspath(args.video)
    if not os.path.exists(video):
        sys.exit(f"Reference video not found: {video}")
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    probe = run_hf_json(["measure", "probe", video, "--json"])
    cuts = run_hf_json(["measure", "cuts", video, "--json"])
    ev_dir = os.path.join(out_dir, "events")
    os.makedirs(ev_dir, exist_ok=True)
    events = run_hf_json(["measure", "events", video, "--map", "--out", ev_dir, "--json"])

    bundle = {"video": os.path.basename(video), "probe": probe, "cuts": cuts, "events": events}
    json_path = os.path.join(out_dir, "ref_measure.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, indent=2)

    shots = cuts.get("shots") or []
    durs = [round(float(s["end"]) - float(s["start"]), 2) for s in shots if "start" in s and "end" in s]
    total_dur = float(probe.get("duration") or (shots[-1]["end"] if shots else 0))
    cpm = round((len(cuts.get("cuts") or []) / total_dur) * 60.0, 1) if total_dur > 0 else 0.0
    med = round(statistics.median(durs), 2) if durs else 0.0
    min_d = min(durs) if durs else 0.0
    max_d = max(durs) if durs else 0.0

    md_lines = [
        f"# 爆款原片节奏拆解卡（{os.path.basename(video)}）",
        "",
        f"- **画幅 / 帧率 / 时长**：`{probe.get('width')}x{probe.get('height')}` @ `{probe.get('fps')}` fps · `{total_dur:.2f}s`",
        f"- **硬切统计**：`{len(cuts.get('cuts') or [])}` 次硬切（`{cpm}` 切/分钟），共 `{len(shots)}` 个镜头",
        f"- **单镜时长分布**：中位数 **`{med}s`** ｜ 最短 `{min_d}s` ｜ 最长 `{max_d}s`",
        "",
        "## 前 12 个镜头节奏锚点（只学节奏，禁止照搬构图）",
        "| # | 起止 (s) | 时长 (s) |",
        "|---|---|---|",
    ]
    for i, s in enumerate(shots[:12], 1):
        st, en = float(s.get("start", 0)), float(s.get("end", 0))
        md_lines.append(f"| {i} | {st:.2f} – {en:.2f} | {en - st:.2f} |")

    md_path = os.path.join(out_dir, "ref_pacing.md")
    Path(md_path).write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[PASS] Measured reference video -> {md_path} ({len(shots)} shots, median {med}s/shot, {cpm} cuts/min)")


def cmd_beats(args):
    proj = os.path.abspath(args.proj)
    audio = args.audio
    if not audio:
        cand = os.path.join(proj, "assets", "audio", "bgm_ducked.mp3")
        if os.path.exists(cand):
            audio = cand
        else:
            bgms = sorted(glob.glob(os.path.join(proj, "assets", "bgm", "*.mp3")))
            if not bgms:
                sys.exit(f"No BGM mp3 found in {proj}")
            audio = bgms[0]
    audio = os.path.abspath(audio)
    data = run_hf_json(["beats", audio, "--json"])
    bts = data.get("beatTimes") or []
    dbs = data.get("downbeats") or bts[::4]
    clean = {
        "track": os.path.basename(audio),
        "bpm": data.get("bpm"),
        "count": data.get("count", len(bts)),
        "beatTimes": bts,
        "downbeats": dbs,
    }
    os.makedirs(os.path.join(proj, "assets", "audio"), exist_ok=True)
    json_out = os.path.join(proj, "assets", "audio", "bgm_beats.json")
    js_out = os.path.join(proj, "assets", "bgm_beats.js")
    raw = json.dumps(clean, ensure_ascii=False, separators=(",", ":"))
    Path(json_out).write_text(raw + "\n", encoding="utf-8")
    Path(js_out).write_text(f"window.__BGM_BEATS = {raw};\n", encoding="utf-8")
    print(f"[PASS] Extracted beats ({clean['bpm']} BPM, {clean['count']} beats, {len(dbs)} downbeats) -> {js_out}")


def load_overlays(proj: str):
    p = os.path.join(proj, "assets", "overlays.json")
    if not os.path.exists(p):
        return []
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save_overlays(proj: str, items: list):
    os.makedirs(os.path.join(proj, "assets"), exist_ok=True)
    p = os.path.join(proj, "assets", "overlays.json")
    Path(p).write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def cmd_add_overlay(args):
    proj = os.path.abspath(args.proj)
    if args.profile == "panghu":
        print("[WARN] 胖虎的花房为暖系手绘风格，请确认该 Registry 积木不含欧美暗黑/SaaS 科技元素！")
    res = run_hf_json(["add", args.block, "--json"], cwd=proj)
    files = res.get("files") or res.get("written") or []
    comp_src = None
    for f in files:
        fp = f if isinstance(f, str) else (f.get("path") or "")
        if fp.startswith("compositions/") and fp.endswith(".html") and "/components/" not in fp:
            comp_src = fp
            break
    if not comp_src:
        cand = f"compositions/{args.block}.html"
        if os.path.exists(os.path.join(proj, cand)):
            comp_src = cand
        else:
            sys.exit(f"Block installed, but could not locate composition HTML. CLI output:\n{json.dumps(res, ensure_ascii=False, indent=2)}")

    ov_id = args.id or f"fx-{args.block}"
    items = [x for x in load_overlays(proj) if x.get("id") != ov_id]
    entry = {
        "id": ov_id,
        "src": comp_src,
        "start": round(float(args.start), 2),
        "duration": round(float(args.duration), 2),
        "zIndex": int(args.z),
    }
    if args.vars:
        entry["vars"] = json.loads(args.vars)
    items.append(entry)
    ov_path = save_overlays(proj, items)
    print(f"[PASS] Registered overlay '{ov_id}' ({comp_src} @ {entry['start']}s+{entry['duration']}s) -> {ov_path}")
    print("       Re-run scaffold_video.py (without --overwrite-acts) to wire it into index.html.")


def cmd_lottie_slot(args):
    proj = os.path.abspath(args.proj)
    src_lottie = os.path.abspath(args.lottie)
    if not os.path.exists(src_lottie):
        sys.exit(f"Lottie file not found: {src_lottie}")

    os.makedirs(os.path.join(proj, "assets", "lottie"), exist_ok=True)
    os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)
    fname = os.path.basename(src_lottie)
    dst_lottie = os.path.join(proj, "assets", "lottie", fname)
    if os.path.abspath(dst_lottie) != src_lottie:
        shutil.copyfile(src_lottie, dst_lottie)

    # Copy bundled dotlottie runtime if cached in _video-core/assets/vendor/dotlottie-web/
    vendor_lottie = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "vendor", "dotlottie-web")
    proj_lib = os.path.join(proj, "lib", "dotlottie-web")
    if os.path.isdir(vendor_lottie) and not os.path.exists(os.path.join(proj_lib, "index.js")):
        shutil.copytree(vendor_lottie, proj_lib, dirs_exist_ok=True)

    ov_id = args.id
    comp_rel = f"compositions/{ov_id}.html"
    comp_path = os.path.join(proj, comp_rel)
    html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; pointer-events: none; }}
    #lottie-canvas {{ position: absolute; left: {args.x}px; top: {args.y}px; width: {args.w}px; height: {args.h}px; }}
  </style>
  <div id="root" data-composition-id="{ov_id}" data-width="{args.stage_w}" data-height="{args.stage_h}">
    <canvas id="lottie-canvas" width="{args.w}" height="{args.h}"></canvas>
  </div>
  <script type="module">
    import {{ DotLottie }} from "./lib/dotlottie-web/index.js";
    DotLottie.setWasmUrl(new URL("./lib/dotlottie-web/dotlottie-player.wasm", import.meta.url).href);
    const player = new DotLottie({{
      canvas: document.getElementById("lottie-canvas"),
      src: "assets/lottie/{fname}",
      autoplay: false,
      loop: {"true" if args.loop else "false"},
      renderConfig: {{ autoResize: false, freezeOnOffscreen: false }},
    }});
    window.__hfLottie = window.__hfLottie || [];
    window.__hfLottie.push(player);
    window.__timelines = window.__timelines || {{}};
    window.__timelines["{ov_id}"] = gsap.timeline({{ paused: true }});
  </script>
</template>
"""
    Path(comp_path).write_text(html, encoding="utf-8")

    items = [x for x in load_overlays(proj) if x.get("id") != ov_id]
    items.append({
        "id": ov_id,
        "src": comp_rel,
        "start": round(float(args.start), 2),
        "duration": round(float(args.duration), 2),
        "zIndex": int(args.z),
    })
    ov_path = save_overlays(proj, items)
    print(f"[PASS] Mounted deterministic dotLottie slot '{ov_id}' ({comp_rel}) -> {ov_path}")
    if not os.path.exists(os.path.join(proj_lib, "index.js")):
        print("[NOTE] Place @lottiefiles/dotlottie-web dist/index.js + dist/dotlottie-player.wasm into:")
        print(f"       {proj_lib} (or cache once in {vendor_lottie})")


def cmd_host_cutout(args):
    inp = os.path.abspath(args.input)
    if not os.path.exists(inp):
        sys.exit(f"Input media not found: {inp}")
    out = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["remove-background", inp, "-o", out, "--device", args.device, "--json"]
    if out.endswith(".webm"):
        cmd += ["--quality", args.quality]
    res = run_hf_json(cmd)
    print(f"[PASS] Local private cutout complete (zero cloud upload) -> {out}")
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_compare(args):
    cmd = ["compare"] + [os.path.abspath(p) for p in args.paths] + ["--out", os.path.abspath(args.out)]
    if args.at is not None:
        cmd += ["--at", str(args.at)]
    if args.labels:
        cmd += ["--labels", args.labels]
    subprocess.check_call(["hyperframes"] + cmd)
    print(f"[PASS] Comparison sheet saved -> {os.path.abspath(args.out)}")


def cmd_keyframes(args):
    proj = os.path.abspath(args.proj)
    out = os.path.abspath(args.out or os.path.join(proj, "snapshots", "keyframes-ghost.png"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = [
        "hyperframes", "keyframes", proj, "--shot", out, "--ghost",
        "--from", str(args.start), "--to", str(args.end), "--samples", str(args.samples),
    ]
    subprocess.check_call(cmd)
    print(f"[PASS] Ghost onion-skin keyframes -> {out}")


def main():
    ap = argparse.ArgumentParser(description="HyperFrames v0.10.43 toolkit for _video-core")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_m = sub.add_parser("measure", help="Quantify reference viral MP4 pacing/cuts/events")
    p_m.add_argument("video")
    p_m.add_argument("--out", required=True)
    p_m.set_defaults(func=cmd_measure)

    p_b = sub.add_parser("beats", help="Extract BGM beat map into bgm_beats.json + assets/bgm_beats.js")
    p_b.add_argument("proj")
    p_b.add_argument("--audio", default="")
    p_b.set_defaults(func=cmd_beats)

    p_o = sub.add_parser("add-overlay", help="Install a Registry block and mount into assets/overlays.json")
    p_o.add_argument("proj")
    p_o.add_argument("block")
    p_o.add_argument("--start", type=float, required=True)
    p_o.add_argument("--duration", type=float, required=True)
    p_o.add_argument("--id", default="")
    p_o.add_argument("--vars", default="")
    p_o.add_argument("--z", type=int, default=25)
    p_o.add_argument("--profile", default="feimao-3d")
    p_o.set_defaults(func=cmd_add_overlay)

    p_l = sub.add_parser("lottie-slot", help="Mount a deterministic dotLottie character layer")
    p_l.add_argument("proj")
    p_l.add_argument("lottie")
    p_l.add_argument("--start", type=float, required=True)
    p_l.add_argument("--duration", type=float, required=True)
    p_l.add_argument("--id", default="lottie-character")
    p_l.add_argument("--x", type=int, default=60)
    p_l.add_argument("--y", type=int, default=960)
    p_l.add_argument("--w", type=int, default=420)
    p_l.add_argument("--h", type=int, default=420)
    p_l.add_argument("--stage-w", type=int, default=1080)
    p_l.add_argument("--stage-h", type=int, default=1920)
    p_l.add_argument("--z", type=int, default=28)
    p_l.add_argument("--no-loop", dest="loop", action="store_false")
    p_l.set_defaults(func=cmd_lottie_slot, loop=True)

    p_h = sub.add_parser("host-cutout", help="Local private background removal for host portrait/clip")
    p_h.add_argument("input")
    p_h.add_argument("-o", "--output", required=True)
    p_h.add_argument("--device", default="auto", choices=["auto", "cpu", "coreml", "cuda"])
    p_h.add_argument("--quality", default="balanced", choices=["fast", "balanced", "best"])
    p_h.set_defaults(func=cmd_host_cutout)

    p_c = sub.add_parser("compare", help="Side-by-side comparison sheet across composition variants")
    p_c.add_argument("paths", nargs="+")
    p_c.add_argument("--out", required=True)
    p_c.add_argument("--at", type=float, default=0.2)
    p_c.add_argument("--labels", default="")
    p_c.set_defaults(func=cmd_compare)

    p_k = sub.add_parser("keyframes", help="Ghost onion-skin motion verification for canvas/WebGL")
    p_k.add_argument("proj")
    p_k.add_argument("--from", dest="start", type=float, default=2.0)
    p_k.add_argument("--to", dest="end", type=float, default=7.0)
    p_k.add_argument("--samples", type=int, default=9)
    p_k.add_argument("--out", default="")
    p_k.set_defaults(func=cmd_keyframes)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
