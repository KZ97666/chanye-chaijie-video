#!/usr/bin/env python3
"""One-command 3D Indicator Video project scaffolder for the「指标」skill.

Usage:
  python3 ~/.gemini/config/skills/指标/scripts/scaffold_indicator.py \
      --ep 03 --slug ma --title "均线"

Creates /Users/leo/.gemini/antigravity/scratch/ai-indicator-<slug>-ep<ep>/
with pre-wired 3D Crystal Engine, GSAP, 3-stage BGM, Doubao 3.0 大壹 TTS script,
caption/stage/cover compositions, and -15.5 LUFS mastering helper.
"""
import argparse
import os
import shutil

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO_CORE_BGM = os.path.expanduser("~/.gemini/config/skills/_video-core/assets/bgm")
SCRATCH_ROOT = "/Users/leo/.gemini/antigravity/scratch"

GSAP_CANDIDATES = [
    os.path.join(SKILL_DIR, "resources", "gsap.min.js"),
    os.path.join(SCRATCH_ROOT, "ai-indicator-vol-ep02", "assets", "vendor", "gsap.min.js"),
    os.path.join(SCRATCH_ROOT, "ai-indicator-kline-ep01", "assets", "vendor", "gsap.min.js"),
]


STAGE_HTML = """<template>
  <style>
    @font-face { font-family: "CJKDisplay"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"), local("STHeiti"); font-weight: 700 900; }
    @font-face { font-family: "CJKDisplay"; src: local("PingFang SC Medium"), local("PingFang SC"); font-weight: 400 699; }
    #root { position: absolute; inset: 0; width: 1080px; height: 1440px; overflow: hidden; background: #050914; }
    canvas#stage { position: absolute; inset: 0; width: 1080px; height: 1440px; display: block; }
  </style>
  <div id="root" data-composition-id="stage" data-width="1080" data-height="1440">
    <canvas id="stage" width="1080" height="1440" data-layout-allow-overflow></canvas>
  </div>
  <script>
    (function () {
      const cv = document.getElementById("stage");
      const g = cv.getContext("2d");
      function render(t) {
        const A = window.__ACTS || [];
        const E = window.IND;
        g.clearRect(0, 0, 1080, 1440);
        for (let i = 0; i < A.length; i++) {
          const a = A[i];
          if (t >= a.start && (t < a.end || i === A.length - 1)) {
            a.draw(g, t, t - a.start);
            return;
          }
        }
        if (A.length > 0) A[0].draw(g, t, Math.max(0, t - A[0].start));
        else if (E) E.drawBackdrop(g, t);
      }
      window.addEventListener("hf-seek", function (e) { render(e.detail.time); });
      render(0);
      window.__timelines = window.__timelines || {};
      window.__timelines["stage"] = gsap.timeline({ paused: true });
    })();
  </script>
</template>
"""

CAPTIONS_HTML = """<template>
  <style>
    @font-face { font-family: "CapFont"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"), local("STHeiti"); font-weight: 700 900; }
    @font-face { font-family: "CapFont"; src: local("PingFang SC Medium"), local("PingFang SC"); font-weight: 400 699; }
    #root { position: absolute; inset: 0; overflow: hidden; pointer-events: none; font-family: "CapFont", sans-serif; }
    #dock {
      position: absolute; left: 52px; right: 52px; top: 1216px; height: 170px;
      display: flex; align-items: center; justify-content: center; text-align: center;
    }
    #cap-text {
      color: #F5F8FF; font-size: 56px; font-weight: 700; line-height: 1.24; letter-spacing: 1px;
      text-shadow: 0 3px 14px rgba(0, 0, 0, 0.85);
    }
    #cap-text .hl {
      color: #F7C548;
      text-shadow: 0 0 18px rgba(247, 197, 72, 0.36), 0 3px 12px rgba(0, 0, 0, 0.85);
    }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1440">
    <div id="dock"><div id="cap-text"></div></div>
  </div>
  <script>
    (function () {
      const el = document.getElementById("cap-text");
      const caps = window.__CAPTIONS || [];
      function render(localT) {
        const t = localT + 0.60;
        let html = "";
        for (let i = 0; i < caps.length; i++) {
          const c = caps[i];
          if (t >= c[0] && t <= c[1]) { html = c[2]; break; }
        }
        el.innerHTML = html;
      }
      window.addEventListener("hf-seek", function (e) { render(e.detail.time); });
      render(0);
      window.__timelines = window.__timelines || {};
      window.__timelines["captions"] = gsap.timeline({ paused: true });
    })();
  </script>
</template>
"""

GEN_VO_TEMPLATE = '''#!/usr/bin/env python3
"""3-mood Doubao Seed-TTS 3.0 (大壹 3.0, rate=6 -> 1.06x) narration + timeline + captions generator."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/.gemini/config/skills/_video-core/scripts"))
import vo_batch as vb

PROJ = __PROJ__
SCRIPT_MD = os.path.join(PROJ, "script.md")

MOODS = {
    "hook": (
        "就像你坐在电脑前跟好朋友聊一件特别逗的反常识奇事，语气风趣幽默、轻松带点小调侃，"
        "语速利落有节奏，带着自然的换气、停顿和反问感，像真人脱口秀科普，绝对不要播音腔、不要端着。"
    ),
    "witty": (
        "用风趣生动、像老朋友面对面唠嗑一样的语气，把技术指标讲得活灵活现。"
        "讲到比喻和幽默金句时带一点点笑意和轻重起伏，换气停顿自然真实，完全像随口讲段子顺便讲明白道理，不要念稿子。"
    ),
    "punch": (
        "用幽默又清醒的语气泼点冷水，既保留一点冷幽默调侃，又在关键提醒和下期预告处压实稳重，"
        "语速干脆自然，绝对不要推销腔、不要播音腔。"
    ),
}

BASE_CFG = {
    "api_version": "v3",
    "model": "doubao-seed-tts-3.0",
    "speaker": "multi_male_dayi_v3_uranus_bigtts",
    "rate": 6,  # speed = 1.06
    "lufs": -15.5,
    "gap": 0.25,
    "cover_dur": 0.60,
    "tail_pad": 0.85,
    "studio_eq": True,
}

# Customize per episode: spoken Chinese numbers -> crisp Arabic display
DISPLAY_SUBS = [
    ("百分之五", "5%"),
    ("五分钟", "5 分钟"),
    ("五天", "5 天"),
    ("七期", "7 期"),
]

# Customize per episode: keywords highlighted in gold (#F7C548)
KEYWORDS = [
    __TITLE__, "K 线", "成交量", "均线", "KDJ", "MACD", "BBI",
]

NUM_RE = re.compile(
    r"((?:第\\s*)?[-+]?\\d+(?:\\.\\d+)?(?:\\s*(?:块(?:\\s*\\d+(?:\\s*毛\\s*\\d+)?)?|毛\\s*\\d+|万股|万手|手|股|倍|天|日|分钟|秒|个|期|%))?)"
)


def fmt_html(txt: str) -> str:
    s = txt.strip("，。！？；：、,.!?;: ")
    for k, v in DISPLAY_SUBS:
        s = s.replace(k, v)
    s = re.sub(r"([\\u4e00-\\u9fff])([A-Za-z0-9])", r"\\1 \\2", s)
    s = re.sub(r"([A-Za-z0-9%])([\\u4e00-\\u9fff])", r"\\1 \\2", s)
    s = re.sub(r"\\s{2,}", " ", s).strip()
    tokens = sorted(set(KEYWORDS), key=len, reverse=True)
    pat = re.compile(
        r"(" + NUM_RE.pattern[1:-1] + "|" + "|".join(re.escape(k) for k in tokens) + r")"
    )
    return pat.sub(r"<span class='hl'>\\1</span>", s)


def main():
    audio_dir = os.path.join(PROJ, "assets", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    sections = vb.parse_script_sections(SCRIPT_MD)
    assert len(sections) >= 2, "script.md MUST use 【1 标题】..【7 标题】 section headers!"

    cursor = BASE_CFG["cover_dur"]
    global_segs = []
    for i, sec in enumerate(sections, 1):
        mood = "hook" if i == 1 else ("punch" if i >= len(sections) - 1 else "witty")
        cfg = dict(BASE_CFG, context=MOODS[mood])
        mp3 = os.path.join(audio_dir, f"seg{i}.mp3")
        js = os.path.join(audio_dir, f"seg{i}.json")
        with open(os.path.join(audio_dir, f"seg{i}.txt"), "w", encoding="utf-8") as f:
            f.write(sec["text"])
        data = vb.synth_segment(sec["text"], mp3, js, cfg, force=False, mock=False)
        shifted_words = [
            {"word": w["word"], "start": round(w["start"] + cursor, 3), "end": round(w["end"] + cursor, 3)}
            for w in data["words"]
        ]
        global_segs.append({
            "index": i, "id": f"seg{i}", "file": f"assets/audio/seg{i}.mp3",
            "label": sec["label"], "mood": mood,
            "start": round(cursor, 3), "end": round(cursor + data["duration"], 3),
            "duration": data["duration"], "text": sec["text"], "words": shifted_words,
        })
        cursor += data["duration"] + BASE_CFG["gap"]

    total_dur = round(global_segs[-1]["end"] + BASE_CFG["tail_pad"], 2)
    acts = []
    for i, seg in enumerate(global_segs):
        s = BASE_CFG["cover_dur"] if i == 0 else seg["start"]
        e = total_dur if i == len(global_segs) - 1 else global_segs[i + 1]["start"]
        acts.append({"id": f"act{i+1:02d}", "segment": seg["label"], "start": round(s, 2), "end": round(e, 2)})

    tl_path = os.path.join(audio_dir, "timeline.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump({
            "profile": "indicator-dayi3-witty",
            "speaker": BASE_CFG["speaker"],
            "rate": BASE_CFG["rate"],
            "total_duration": total_dur,
            "segments": global_segs,
            "acts": acts,
        }, f, ensure_ascii=False, indent=2)

    raw_caps = vb.build_captions(global_segs, max_chars=15, keywords=[])
    polished = [[s, e, fmt_html(re.sub(r"<[^>]+>", "", h))] for s, e, h in raw_caps]
    with open(os.path.join(PROJ, "assets", "captions.js"), "w", encoding="utf-8") as f:
        f.write("window.__CAPTIONS = " + json.dumps(polished, ensure_ascii=False, indent=2) + ";\\n")

    print(f"DONE: {len(global_segs)} segs | {total_dur:.2f}s | {len(polished)} captions")
    for a in acts:
        aid, ast, aen, alb = a["id"], a["start"], a["end"], a["segment"]
        print(f"  {aid} [{ast:6.2f} -> {aen:6.2f}] ({aen-ast:5.2f}s) {alb}")


if __name__ == "__main__":
    main()
'''


def main():
    ap = argparse.ArgumentParser(description="Scaffold a new 3D Indicator Video project")
    ap.add_argument("--ep", required=True, help="Episode number, e.g. 03")
    ap.add_argument("--slug", required=True, help="Short ASCII slug, e.g. ma / kdj / bbi / boll")
    ap.add_argument("--title", required=True, help="Indicator Chinese title, e.g. 均线")
    ap.add_argument("--dir", default="", help="Optional custom output directory")
    args = ap.parse_args()

    ep = args.ep.zfill(2)
    proj = args.dir or os.path.join(SCRATCH_ROOT, f"ai-indicator-{args.slug}-ep{ep}")
    for sub in ("assets/vendor", "assets/audio", "compositions", "tools"):
        os.makedirs(os.path.join(proj, sub), exist_ok=True)

    # Copy 3D Crystal Engine
    shutil.copy2(
        os.path.join(SKILL_DIR, "resources", "indicator_3d_engine.js"),
        os.path.join(proj, "assets", "indicator_3d_engine.js"),
    )
    # Copy GSAP
    for cand in GSAP_CANDIDATES:
        if os.path.exists(cand):
            shutil.copy2(cand, os.path.join(proj, "assets", "vendor", "gsap.min.js"))
            break
    # Copy 3-stage BGM tracks
    bgm_map = {
        "03-inspired.mp3": "bgm1_witty.mp3",
        "01-tech-live.mp3": "bgm2_mid.mp3",
        "06-perspectives.mp3": "bgm3_end.mp3",
    }
    for src_name, dst_name in bgm_map.items():
        src = os.path.join(VIDEO_CORE_BGM, src_name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(proj, "assets", "audio", dst_name))

    # Write compositions
    with open(os.path.join(proj, "compositions", "stage.html"), "w", encoding="utf-8") as f:
        f.write(STAGE_HTML)
    with open(os.path.join(proj, "compositions", "captions.html"), "w", encoding="utf-8") as f:
        f.write(CAPTIONS_HTML)

    # Write gen_vo.py
    gv = GEN_VO_TEMPLATE.replace("__PROJ__", repr(proj)).replace("__TITLE__", repr(args.title))
    with open(os.path.join(proj, "tools", "gen_vo.py"), "w", encoding="utf-8") as f:
        f.write(gv)

    # Copy master_mp4.py
    master_src = os.path.join(SKILL_DIR, "scripts", "master_mp4.py")
    if os.path.exists(master_src):
        shutil.copy2(master_src, os.path.join(proj, "tools", "master_mp4.py"))

    print(f"SCAFFOLDED: {proj}")
    print(f"  Episode: {ep} · {args.title} ({args.slug})")
    print("  Next: write script.md (with 【1 ..】..【7 ..】), tools/build_data.py, run gen_vo.py -> polish & mix -> act01..07.js + cover.html -> check -> QC -> render -> master_mp4.py")


if __name__ == "__main__":
    main()
