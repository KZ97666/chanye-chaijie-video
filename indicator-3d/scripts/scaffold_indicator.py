#!/usr/bin/env python3
"""One-command 2.0 Black-Studio True 3D Indicator Video scaffolder for「指标老掌柜」.

Usage:
  python3 ~/.gemini/config/skills/指标/scripts/scaffold_indicator.py \
      --ep 04 --slug kdj --title "KDJ"

Creates /Users/leo/.gemini/antigravity/scratch/ai-indicator-<slug>-ep<ep>-v2/
with pre-wired:
  - Blender 4.5 Black-Studio lib (blender/blender_studio_lib.py)
  - Dual-stage Cinema BGM (02-the-complex.mp3 + 05-industrial-cinematic.mp3)
  - 2.0 Frameless HUD (compositions/hud.html: 1.34x line gap, auto side/vertical leaders,
    指标老掌柜 7-station roadmap, full-frame scrims, persistent disclaimer)
  - Minimalist 2-line 3D Cover (compositions/cover.html) & Mobile Captions (compositions/captions.html)
  - 5-Act Doubao 3.0 Dayi TTS generator with truncation audit (tools/gen_vo.py)
  - 2-Pass -15.5 LUFS mastering helper (tools/master_mp4.py)
"""
import argparse
import os
import shutil

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO_CORE_BGM = os.path.expanduser("~/.gemini/config/skills/_video-core/assets/bgm")
BLENDER_LIB_CANDIDATES = [
    "/Users/leo/Movies/逻辑黑箱/制作工具/scripts/blender_studio_lib.py",
    "/Users/leo/.gemini/antigravity/scratch/ai-indicator-ma-ep03-v2/blender/blender_studio_lib.py",
]
SCRATCH_ROOT = "/Users/leo/.gemini/antigravity/scratch"

GSAP_CANDIDATES = [
    os.path.join(SKILL_DIR, "resources", "gsap.min.js"),
    os.path.join(SCRATCH_ROOT, "ai-indicator-ma-ep03-v2", "assets", "vendor", "gsap.min.js"),
    os.path.join(SCRATCH_ROOT, "ai-indicator-vol-ep02", "assets", "vendor", "gsap.min.js"),
]


COVER_HTML = """<template>
  <style>
    @font-face { font-family: "CoverCJK"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"), local("STHeiti"); font-weight: 700 900; }
    @font-face { font-family: "CoverCJK"; src: local("PingFang SC Medium"), local("PingFang SC"); font-weight: 400 699; }
    #root { position: absolute; inset: 0; width: 1080px; height: 1440px; overflow: hidden; font-family: "CoverCJK", sans-serif; }
    #cover-wrap { position: absolute; inset: 0; background: #000; }
    img.hero { position: absolute; inset: 0; width: 1080px; height: 1440px; object-fit: cover; display: block; }
    .disclaimer {
      position: absolute; left: 56px; top: 34px;
      font-size: 28px; font-weight: 400; color: rgba(168, 178, 198, 0.56);
    }
    .safe-head {
      position: absolute; left: 88px; right: 88px; top: 196px;
      display: flex; flex-direction: column; gap: 14px;
    }
    .meta-row { display: flex; align-items: center; gap: 22px; margin-bottom: 10px; }
    .ep-tag {
      display: inline-flex; align-items: center;
      padding: 8px 26px; border-radius: 8px;
      background: linear-gradient(135deg, #D9A94E 0%, #F7D47A 100%);
      color: #07080C; font-size: 34px; font-weight: 900; letter-spacing: 1px;
    }
    .brand { font-size: 34px; font-weight: 700; color: rgba(235, 240, 250, 0.82); letter-spacing: 4px; }
    .t1 { font-size: 104px; font-weight: 900; color: #FFFFFF; line-height: 1.05; letter-spacing: 2px; text-shadow: 0 8px 34px rgba(0, 0, 0, 0.72); }
    .t2 {
      font-size: 120px; font-weight: 900; line-height: 1.04;
      background: linear-gradient(180deg, #FFE8A3 0%, #EAB543 68%, #C48A1E 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      filter: drop-shadow(0 6px 28px rgba(234, 181, 67, 0.32));
    }
  </style>
  <div id="root" data-composition-id="cover" data-width="1080" data-height="1440">
    <div id="cover-wrap">
      <img class="hero" src="assets/cover_3d_raw.png" alt="3D Cover" />
      <div class="disclaimer">本视频仅为知识科普，不构成任何投资建议</div>
      <div class="safe-head">
        <div class="meta-row">
          <span class="ep-tag">__EP__ · __TITLE__</span>
          <span class="brand">指标老掌柜</span>
        </div>
        <div class="t1">反常识第一行</div>
        <div class="t2">直击痛点问句？</div>
      </div>
    </div>
  </div>
  <script>
    (function () {
      const wrap = document.getElementById("cover-wrap");
      function render(t) {
        if (t <= 0.52) wrap.style.opacity = "1";
        else if (t >= 0.80) wrap.style.opacity = "0";
        else {
          const u = (t - 0.52) / 0.28;
          const ease = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
          wrap.style.opacity = (1 - ease).toFixed(4);
        }
      }
      window.addEventListener("hf-seek", function (e) { render(e.detail.time); });
      render(0);
      window.__timelines = window.__timelines || {};
      window.__timelines["cover"] = gsap.timeline({ paused: true });
    })();
  </script>
</template>
"""


HUD_HTML = """<template>
  <style>
    @font-face { font-family: "HudCJK"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"), local("STHeiti"); font-weight: 700 900; }
    @font-face { font-family: "HudCJK"; src: local("PingFang SC Medium"), local("PingFang SC"); font-weight: 400 699; }
    #root { position: absolute; inset: 0; width: 1080px; height: 1440px; overflow: hidden; pointer-events: none; }
    canvas#hud { position: absolute; inset: 0; width: 1080px; height: 1440px; display: block; }
  </style>
  <div id="root" data-composition-id="hud" data-width="1080" data-height="1440">
    <canvas id="hud" width="1080" height="1440" data-layout-allow-overflow></canvas>
  </div>
  <script>
    (function () {
      const cv = document.getElementById("hud");
      const g = cv.getContext("2d");
      const FONT = '"HudCJK", "PingFang SC", sans-serif';
      const NUM = '"DIN Alternate", "Helvetica Neue", "HudCJK", sans-serif';
      const C = {
        white: "#F6F8FF", gold: "#F7D47A", amber: "#EAB543",
        purple: "#C2A4FF", cyan: "#5CE1FF", red: "#FF6B81",
        green: "#3AE8A6", muted: "rgba(182, 194, 218, 0.78)",
      };

      function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
      function inv(v, a, b) { return clamp((v - a) / (b - a || 1e-6), 0, 1); }
      function lerp(a, b, u) { return a + (b - a) * u; }
      function easeOut(u) { u = clamp(u, 0, 1); return 1 - Math.pow(1 - u, 3); }

      /* 2.0 Frameless Apple-Keynote In-Place Technical Tag:
       * - ZERO rounded PPT boxes
       * - Generous 1.34x CJK two-line spacing (>=14px clear air)
       * - Smart side/vertical hairline leader that NEVER crosses text */
      function drawTag(x, y, mainTxt, subTxt, accent, opts) {
        opts = opts || {};
        const align = opts.align || "center";
        const fs = opts.fs || 34;
        const subFs = Math.round(fs * 0.72);
        const subGap = Math.round(fs * 1.34);
        const alpha = opts.alpha != null ? opts.alpha : 1;
        if (alpha <= 0.02) return;

        g.save();
        g.globalAlpha = alpha;

        if (opts.dotX != null && opts.dotY != null) {
          let sx = x;
          let sy = y;
          if (align === "left" && opts.dotX < x - 12) {
            sx = x - 18;
            sy = subTxt ? y + Math.round(subGap * 0.35) : y;
          } else if (align === "right" && opts.dotX > x + 12) {
            sx = x + 18;
            sy = subTxt ? y + Math.round(subGap * 0.35) : y;
          } else if (opts.dotY > y) {
            sy = subTxt ? (y + subGap + Math.round(subFs * 0.5) + 12) : (y + Math.round(fs * 0.5) + 12);
          } else {
            sy = y - Math.round(fs * 0.5) - 12;
          }
          g.strokeStyle = accent; g.lineWidth = 2.2; g.globalAlpha = alpha * 0.80;
          g.beginPath(); g.moveTo(sx, sy); g.lineTo(opts.dotX, opts.dotY); g.stroke();
          g.fillStyle = accent; g.globalAlpha = alpha;
          g.beginPath(); g.arc(opts.dotX, opts.dotY, 5.5, 0, Math.PI * 2); g.fill();
        }

        g.textAlign = align; g.textBaseline = "middle";
        g.shadowColor = "rgba(0, 0, 0, 0.96)"; g.shadowBlur = 16;
        g.font = `900 ${fs}px ${FONT}`; g.fillStyle = accent;
        g.fillText(mainTxt, x, y);

        if (subTxt) {
          g.font = `700 ${subFs}px ${FONT}`; g.fillStyle = C.white;
          g.fillText(subTxt, x, y + subGap);
        }
        g.restore();
      }

      /* Use sparingly (<70% of runtime) — omit on >=30% cinema climax shots!
       * NEVER duplicate a number already shown on an in-place drawTag! */
      function drawEditorialHeader(kicker, mainLeft, rightLabel, rightVal, accent, subRight) {
        g.save();
        g.textAlign = "left"; g.textBaseline = "middle";
        g.font = `700 30px ${FONT}`; g.fillStyle = accent;
        g.fillText(kicker, 80, 146);

        g.fillStyle = accent; g.globalAlpha = 0.55;
        g.fillRect(80, 180, 920, 2);
        g.globalAlpha = 1;

        if (mainLeft) {
          g.font = `800 42px ${FONT}`; g.fillStyle = C.white;
          g.fillText(mainLeft, 80, 252);
        }
        if (rightVal) {
          g.textAlign = "right";
          if (rightLabel) {
            g.font = `700 26px ${FONT}`; g.fillStyle = C.muted;
            g.fillText(rightLabel, 1000, 214);
          }
          g.shadowColor = accent; g.shadowBlur = 22;
          g.font = `900 76px ${NUM}`; g.fillStyle = accent;
          g.fillText(rightVal, 1000, 286);
          g.shadowBlur = 0;
          if (subRight) {
            g.font = `800 30px ${FONT}`; g.fillStyle = C.red;
            g.fillText(subRight, 1000, 360);
          }
        }
        g.restore();
      }

      function drawDisclaimer() {
        g.save();
        g.font = `400 28px ${FONT}`; g.fillStyle = "rgba(170, 180, 200, 0.58)";
        g.textAlign = "left"; g.textBaseline = "middle";
        g.fillText("本视频仅为知识科普，不构成任何投资建议", 56, 46);
        g.restore();
      }

      function drawHeroQuote(kicker, line1, line2, foot, accent, alpha) {
        if (alpha <= 0.01) return;
        g.save();
        g.globalAlpha = alpha;
        g.fillStyle = "rgba(0, 0, 0, 0.86)";
        g.fillRect(0, 0, 1080, 1440);

        g.textAlign = "center"; g.textBaseline = "middle";
        g.font = `700 32px ${FONT}`; g.fillStyle = C.muted;
        g.fillText(kicker, 540, 412);
        g.fillStyle = accent; g.fillRect(460, 458, 160, 3);

        g.shadowColor = accent; g.shadowBlur = 28;
        g.font = `900 78px ${FONT}`; g.fillStyle = accent;
        g.fillText(line1, 540, 550);
        g.shadowBlur = 0;

        if (line2) {
          g.font = `900 62px ${FONT}`; g.fillStyle = C.white;
          g.fillText(line2, 540, 662);
        }
        if (foot) {
          g.font = `600 32px ${FONT}`; g.fillStyle = C.muted;
          g.fillText(foot, 540, 764);
        }
        drawDisclaimer();
        g.restore();
      }

      function drawFramelessRoadmap(lt, currentEpNum) {
        const items = [
          { n: "01", name: "K 线" },
          { n: "02", name: "成交量" },
          { n: "03", name: "均线 (MA)" },
          { n: "04", name: "KDJ" },
          { n: "05", name: "MACD" },
          { n: "06", name: "BBI" },
          { n: "07", name: "组合框架" },
        ];
        const fadeOut = 1 - easeOut(inv(lt, 7.0, 7.6));
        g.save();
        g.globalAlpha = fadeOut;
        g.fillStyle = "rgba(0, 0, 0, 0.88)";
        g.fillRect(0, 0, 1080, 1440);

        g.textAlign = "left"; g.textBaseline = "middle";
        g.font = `900 54px ${FONT}`; g.fillStyle = C.white;
        g.fillText("指标老掌柜 · 7 站底层体系", 84, 178);
        g.fillStyle = C.amber; g.fillRect(84, 224, 912, 2);

        items.forEach((it, idx) => {
          const epNo = idx + 1;
          const status = epNo < currentEpNum ? "done" : (epNo === currentEpNum ? "now" : (epNo === currentEpNum + 1 ? "next" : "wait"));
          const p = easeOut(inv(lt, idx * 0.16, idx * 0.16 + 0.65));
          const y = 304 + idx * 108;
          const isNow = status === "now";
          g.save();
          g.globalAlpha = p * fadeOut;
          g.translate((1 - p) * 32, 0);

          if (isNow) {
            const hl = g.createLinearGradient(84, y, 996, y);
            hl.addColorStop(0, "rgba(234, 181, 67, 0.22)");
            hl.addColorStop(1, "rgba(234, 181, 67, 0.0)");
            g.fillStyle = hl; g.fillRect(84, y - 42, 912, 84);
            g.fillStyle = C.amber; g.fillRect(84, y - 42, 6, 84);
          }

          g.font = `900 36px ${NUM}`;
          g.fillStyle = isNow ? C.gold : (status === "done" ? C.green : C.muted);
          g.fillText(it.n, 118, y);

          g.font = `${isNow ? 900 : 600} ${isNow ? 48 : 38}px ${FONT}`;
          g.fillStyle = isNow ? C.white : (status === "done" ? "rgba(230,240,255,0.85)" : "rgba(140,154,180,0.58)");
          g.fillText(it.name, 206, y);

          g.textAlign = "right";
          if (isNow) {
            g.font = `800 32px ${FONT}`; g.fillStyle = C.gold; g.fillText("本期解锁 ●", 980, y);
          } else if (status === "done") {
            g.font = `700 28px ${FONT}`; g.fillStyle = C.green; g.fillText("已完结 ✓", 980, y);
          } else if (status === "next") {
            g.font = `700 28px ${FONT}`; g.fillStyle = C.cyan; g.fillText("下期预告 →", 980, y);
          }
          g.restore();
        });
        drawDisclaimer();
        g.restore();
      }

      function render(t) {
        g.clearRect(0, 0, 1080, 1440);
        const topV = g.createLinearGradient(0, 0, 0, 410);
        topV.addColorStop(0, "rgba(0, 0, 0, 0.94)");
        topV.addColorStop(0.65, "rgba(0, 0, 0, 0.78)");
        topV.addColorStop(1, "rgba(0, 0, 0, 0)");
        g.fillStyle = topV; g.fillRect(0, 0, 1080, 410);

        const botV = g.createLinearGradient(0, 1140, 0, 1440);
        botV.addColorStop(0, "rgba(0, 0, 0, 0)");
        botV.addColorStop(0.45, "rgba(0, 0, 0, 0.74)");
        botV.addColorStop(1, "rgba(0, 0, 0, 0.94)");
        g.fillStyle = botV; g.fillRect(0, 1140, 1080, 300);

        drawDisclaimer();
        if (t < 0.55) return;

        // TODO: Wire episode timeline acts here!
        // Remember 2.0 rules:
        //  1. >=30% climax shots WITHOUT drawEditorialHeader (pure 3D + in-place tags)
        //  2. <=3 drawTags per frame, NEVER touching 3D rails/pillars/rings
        //  3. NEVER duplicate numbers between header & drawTag
        //  4. NEVER overlap ending brand text with ending subtitle
        drawEditorialHeader("__EP__ · __TITLE__", "2.0 黑棚真 3D 骨架已就绪", "", "", C.gold);
      }

      window.addEventListener("hf-seek", function (e) { render(e.detail.time); });
      render(0);
      window.__timelines = window.__timelines || {};
      window.__timelines["hud"] = gsap.timeline({ paused: true });
    })();
  </script>
</template>
"""


CAPTIONS_HTML = """<template>
  <style>
    @font-face { font-family: "CapFont"; src: local("PingFang SC Medium"), local("PingFang SC"), local("Hiragino Sans GB W3"); font-weight: 100 599; }
    @font-face { font-family: "CapFont"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"); font-weight: 600 900; }
    #root { position: absolute; inset: 0; overflow: hidden; pointer-events: none; font-family: "CapFont", sans-serif; }
    #dock {
      position: absolute; left: 54px; right: 54px; bottom: 120px; height: 128px;
      display: flex; align-items: center; justify-content: center; text-align: center;
    }
    #cap-text {
      color: #F6F8FF; font-size: 52px; font-weight: 500; line-height: 1.24; letter-spacing: 1px;
      -webkit-text-stroke: 1.1px rgba(0, 0, 0, 0.72); paint-order: stroke fill;
      text-shadow: 0 2px 12px rgba(0, 0, 0, 0.90), 0 1px 2px rgba(0, 0, 0, 0.95);
    }
    #cap-text .hl {
      color: #F7C548;
      text-shadow: 0 0 20px rgba(247, 197, 72, 0.40), 0 4px 14px rgba(0, 0, 0, 0.94);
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
        const t = localT + 0.56;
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
"""2.0 3-mood Doubao Seed-TTS 3.0 (大壹 3.0, rate=6 -> 1.06x) narration + truncation audit."""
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
        "就像你坐在电脑前跟好朋友聊一件特别反常识的奇事，语气犀利幽默、节奏紧凑利落，"
        "带着自然的换气、停顿和反问感，像真人脱口秀科普，绝对不要播音腔、不要端着。"
    ),
    "witty": (
        "用风趣生动、像老朋友面对面唠嗑一样的语气，把技术指标讲得活灵活现。"
        "讲到比喻和幽默金句时带一点点笑意和轻重起伏，换气停顿自然真实，完全像随口讲段子顺便算清账，不要念稿子。"
    ),
    "punch": (
        "用幽默又清醒的语气泼点冷水，既保留冷幽默调侃，又在关键提醒和下期预告处压实稳重，"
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
    "cover_dur": 0.56,
    "tail_pad": 0.85,
    "studio_eq": True,
}

# Customize per episode: spoken Chinese numbers -> crisp Arabic display
DISPLAY_SUBS = [
    ("百分之二十", "20%"),
    ("百分之八十", "80%"),
    ("四分钟", "4 分钟"),
    ("七站", "7 站"),
]

# Customize per episode: keywords highlighted in gold (#F7C548)
KEYWORDS = [
    __TITLE__, "指标老掌柜", "K 线", "成交量", "均线", "KDJ", "MACD", "BBI",
]

NUM_RE = re.compile(
    r"((?:第\\s*)?[-+]?\\d+(?:\\.\\d+)?(?:\\s*(?:块(?:\\s*\\d+(?:\\s*毛\\s*\\d+)?)?|毛\\s*\\d+|元|万股|万手|手|股|倍|天|日|分钟|秒|个|期|站|%))?)"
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
    assert len(sections) >= 3, "script.md MUST use 【1 标题】..【5 标题】 section headers!"

    cursor = BASE_CFG["cover_dur"]
    global_segs = []
    for i, sec in enumerate(sections, 1):
        mood = "hook" if i == 1 else ("punch" if i == len(sections) else "witty")
        cfg = dict(BASE_CFG, context=MOODS[mood])
        mp3 = os.path.join(audio_dir, f"seg{i}.mp3")
        js = os.path.join(audio_dir, f"seg{i}.json")
        with open(os.path.join(audio_dir, f"seg{i}.txt"), "w", encoding="utf-8") as f:
            f.write(sec["text"])
        data = vb.synth_segment(sec["text"], mp3, js, cfg, force=False, mock=False)
        dur = data["duration"]
        last_w = data["words"][-1]["end"] if data["words"] else 0.0
        gap = round(dur - last_w, 3)
        warn = "  ⚠️ TRUNCATION RISK (>1.5s gap)!" if gap > 1.5 else ""
        if dur > 60.0:
            warn += "  ⚠️ SEGMENT > 60s!"
        print(f"  [AUDIT seg{i}] dur={dur:.2f}s | last_word={last_w:.2f}s | gap={gap:.2f}s{warn}")

        shifted_words = [
            {"word": w["word"], "start": round(w["start"] + cursor, 3), "end": round(w["end"] + cursor, 3)}
            for w in data["words"]
        ]
        global_segs.append({
            "index": i, "id": f"seg{i}", "file": f"assets/audio/seg{i}.mp3",
            "label": sec["label"], "mood": mood,
            "start": round(cursor, 3), "end": round(cursor + dur, 3),
            "duration": dur, "text": sec["text"], "words": shifted_words,
        })
        cursor += dur + BASE_CFG["gap"]

    total_dur = round(global_segs[-1]["end"] + BASE_CFG["tail_pad"], 2)
    acts = []
    for i, seg in enumerate(global_segs):
        s = BASE_CFG["cover_dur"] if i == 0 else seg["start"]
        e = total_dur if i == len(global_segs) - 1 else global_segs[i + 1]["start"]
        acts.append({"id": f"act{i+1:02d}", "segment": seg["label"], "start": round(s, 2), "end": round(e, 2)})

    tl_path = os.path.join(audio_dir, "timeline.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump({
            "profile": "indicator-dayi3-cinema-v2",
            "brand": "指标老掌柜",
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
    ap = argparse.ArgumentParser(description="Scaffold a 2.0 Black-Studio True 3D Indicator Video project")
    ap.add_argument("--ep", required=True, help="Episode number, e.g. 04")
    ap.add_argument("--slug", required=True, help="Short ASCII slug, e.g. kdj / bbi / boll")
    ap.add_argument("--title", required=True, help="Indicator Chinese title, e.g. KDJ")
    ap.add_argument("--dir", default="", help="Optional custom output directory")
    args = ap.parse_args()

    ep = args.ep.zfill(2)
    proj = args.dir or os.path.join(SCRATCH_ROOT, f"ai-indicator-{args.slug}-ep{ep}-v2")
    import benchmark
    record = benchmark.verify(proj, args.title)
    os.makedirs(proj, exist_ok=False)
    shutil.copyfile(record, os.path.join(proj, "开工.json"))
    for sub in ("assets/vendor", "assets/audio", "assets/video", "blender", "compositions", "sfx", "tools"):
        os.makedirs(os.path.join(proj, sub), exist_ok=True)

    # Copy Blender Black-Studio lighting library
    for cand in BLENDER_LIB_CANDIDATES:
        if os.path.exists(cand):
            shutil.copy2(cand, os.path.join(proj, "blender", "blender_studio_lib.py"))
            break

    # Copy GSAP
    for cand in GSAP_CANDIDATES:
        if os.path.exists(cand):
            shutil.copy2(cand, os.path.join(proj, "assets", "vendor", "gsap.min.js"))
            break

    # Copy 2.0 Dual-Stage High-Tension Cinema BGM tracks
    bgm_map = {
        "02-the-complex.mp3": "bgm_stage1_complex.mp3",
        "05-industrial-cinematic.mp3": "bgm_stage2_industrial.mp3",
    }
    for src_name, dst_name in bgm_map.items():
        src = os.path.join(VIDEO_CORE_BGM, src_name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(proj, "assets", "audio", dst_name))

    # Write 2.0 compositions
    with open(os.path.join(proj, "compositions", "cover.html"), "w", encoding="utf-8") as f:
        f.write(COVER_HTML.replace("__EP__", ep).replace("__TITLE__", args.title))
    with open(os.path.join(proj, "compositions", "hud.html"), "w", encoding="utf-8") as f:
        f.write(HUD_HTML.replace("__EP__", ep).replace("__TITLE__", args.title))
    with open(os.path.join(proj, "compositions", "captions.html"), "w", encoding="utf-8") as f:
        f.write(CAPTIONS_HTML)

    # Write 2.0 gen_vo.py
    gv = GEN_VO_TEMPLATE.replace("__PROJ__", repr(proj)).replace("__TITLE__", repr(args.title))
    with open(os.path.join(proj, "tools", "gen_vo.py"), "w", encoding="utf-8") as f:
        f.write(gv)

    # Copy master_mp4.py
    master_src = os.path.join(SKILL_DIR, "scripts", "master_mp4.py")
    if os.path.exists(master_src):
        shutil.copy2(master_src, os.path.join(proj, "tools", "master_mp4.py"))

    print(f"SCAFFOLDED 2.0 CINEMA PROJECT: {proj}")
    print(f"  Brand: 指标老掌柜 | Episode: {ep} · {args.title} ({args.slug})")
    print("  Pipeline: script.md (5 acts, <58s/act) -> gen_vo.py -> CC0 foley + polish_and_mix.py -> Blender 4.5 (pilot -> 5 scenes) -> hud/cover/index -> hyperframes check -> full-state snapshot QC -> 24fps render -> master_mp4.py")


if __name__ == "__main__":
    main()
