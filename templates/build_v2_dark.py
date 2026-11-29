import json
import os
import re

ROOT = "/Users/leo/.gemini/antigravity/scratch/ascend-server-video"
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
COMP_DIR = os.path.join(ROOT, "compositions")
os.makedirs(COMP_DIR, exist_ok=True)

segs = {}
for i in range(1, 6):
    with open(os.path.join(AUDIO_DIR, f"seg{i}.json"), "r", encoding="utf-8") as f:
        segs[i] = json.load(f)

COVER_DUR = 0.60
GAP = 0.30
slots = {}
cursor = COVER_DUR
for i in range(1, 6):
    dur = round(segs[i]["duration"] + (0.80 if i == 5 else GAP), 3)
    slots[i] = {"start": round(cursor, 3), "duration": dur, "audio_dur": segs[i]["duration"]}
    cursor = round(cursor + dur, 3)

TOTAL_DUR = round(cursor, 3)

def fmt_time(sec: float) -> str:
    m = int(sec // 60)
    s = int(sec % 60)
    return f"{m:02d}:{s:02d}"

TOTAL_STR = fmt_time(TOTAL_DUR)

# Generate bottom ruler ticks SVG once
ruler_ticks = []
for x in range(56, 1025, 22):
    h = 10 if ((x - 56) % 110 == 0) else 5
    op = "0.28" if h == 10 else "0.14"
    ruler_ticks.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#8ba5be" stroke-opacity="{op}" stroke-width="1.5"/>')
RULER_SVG = f'<svg width="1080" height="14" viewBox="0 0 1080 14" style="position:absolute;bottom:24px;left:0;">{"".join(ruler_ticks)}</svg>'

def chrome_html(sec_idx: int, topic_right: str, eyebrow: str, title: str, subtitle: str, start_sec: float) -> str:
    # Build 5-segment bottom progress bar
    segs_html = []
    for k in range(1, 6):
        is_past = k < sec_idx
        is_cur = k == sec_idx
        bar_bg = "#e5b567" if is_past else "rgba(139,165,190,0.20)"
        num_col = "#e5b567" if (is_cur or is_past) else "#5d748a"
        fill_div = f'<div id="prog-active-{sec_idx}" style="height:100%;width:100%;background:#e5b567;border-radius:3px;transform-origin:left center;"></div>' if is_cur else ""
        segs_html.append(f'''
          <div style="flex:1;display:flex;flex-direction:column;gap:8px;">
            <div style="height:5px;border-radius:3px;background:{bar_bg};overflow:hidden;">{fill_div}</div>
            <div style="font-family:'JetBrains Mono',monospace;font-size:20px;font-weight:700;color:{num_col};">{k:02d}</div>
          </div>''')
    return f'''
    <!-- Architectural left hairline & top-right diagonal hatches -->
    <div class="arch-left-line"></div>
    <svg width="260" height="220" viewBox="0 0 260 220" style="position:absolute;top:0;right:0;pointer-events:none;opacity:0.18;">
      <line x1="60" y1="0" x2="260" y2="200" stroke="#e5b567" stroke-width="1"/>
      <line x1="95" y1="0" x2="260" y2="165" stroke="#8ba5be" stroke-width="1"/>
      <line x1="130" y1="0" x2="260" y2="130" stroke="#8ba5be" stroke-width="1"/>
      <line x1="165" y1="0" x2="260" y2="95" stroke="#8ba5be" stroke-width="1"/>
    </svg>

    <!-- Top Institutional Bar -->
    <div class="top-bar">
      <div style="display:flex;align-items:center;gap:14px;">
        <div class="brand-icon">
          <svg width="26" height="26" viewBox="0 0 26 26">
            <rect x="3" y="12" width="4" height="10" rx="1.5" fill="#e5b567"/>
            <rect x="11" y="6" width="4" height="16" rx="1.5" fill="#e5b567"/>
            <rect x="19" y="9" width="4" height="13" rx="1.5" fill="#35c08a"/>
          </svg>
        </div>
        <span class="top-brand">算力产业拆解</span>
      </div>
      <div class="top-topic">{topic_right}</div>
    </div>
    <div class="top-divider"><div class="top-divider-gold"></div></div>

    <!-- Section Hero Header -->
    <div class="hero-header">
      <div>
        <div class="hero-eyebrow">{eyebrow}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-sub">{subtitle}</div>
      </div>
      <div class="hero-watermark">{sec_idx:02d}</div>
    </div>

    <!-- Bottom 5-Chapter Progress Rail -->
    <div class="bottom-rail">
      <div style="display:flex;gap:12px;width:100%;">
        {"".join(segs_html)}
      </div>
      <div class="timecode">{fmt_time(start_sec)} / {TOTAL_STR}</div>
    </div>
    {RULER_SVG}
    '''

SHARED_DARK_CSS = """
@font-face {
  font-family: 'PingFangCN';
  src: local('PingFang SC Semibold'), local('PingFangSC-Semibold'), local('Hiragino Sans GB W6');
  font-weight: 700;
}
@font-face {
  font-family: 'PingFangCN';
  src: local('PingFang SC Medium'), local('PingFangSC-Medium'), local('Hiragino Sans GB W3');
  font-weight: 500;
}
@font-face {
  font-family: 'PingFangCN';
  src: local('PingFang SC Regular'), local('PingFangSC-Regular'), local('Hiragino Sans GB W3');
  font-weight: 400;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
#root {
  position: absolute;
  inset: 0;
  width: 1080px;
  height: 1440px;
  overflow: hidden;
  font-family: 'Inter', 'PingFangCN', sans-serif;
  color: #f3f6fa;
  background:
    radial-gradient(circle at 78% 14%, rgba(229, 181, 103, 0.11) 0%, transparent 44%),
    radial-gradient(circle at 18% 78%, rgba(53, 192, 138, 0.07) 0%, transparent 46%),
    linear-gradient(rgba(139, 165, 190, 0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(139, 165, 190, 0.045) 1px, transparent 1px),
    linear-gradient(170deg, #070e15 0%, #0b1622 52%, #08111a 100%);
  background-size: 100% 100%, 100% 100%, 44px 44px, 44px 44px, 100% 100%;
}
.arch-left-line {
  position: absolute;
  left: 42px;
  top: 106px;
  bottom: 92px;
  width: 1px;
  background: rgba(139, 165, 190, 0.16);
}
.top-bar {
  position: absolute;
  top: 42px;
  left: 64px;
  right: 64px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.brand-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: #11202f;
  border: 1px solid rgba(229, 181, 103, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
}
.top-brand {
  font-size: 26px;
  font-weight: 700;
  color: #e8eef4;
  letter-spacing: 0.04em;
}
.top-topic {
  font-size: 25px;
  font-weight: 700;
  color: #e5b567;
  letter-spacing: 0.06em;
}
.top-divider {
  position: absolute;
  top: 102px;
  left: 64px;
  right: 64px;
  height: 1px;
  background: rgba(139, 165, 190, 0.22);
}
.top-divider-gold {
  width: 148px;
  height: 2px;
  background: #e5b567;
  margin-top: -1px;
}
.hero-header {
  position: absolute;
  top: 124px;
  left: 68px;
  right: 68px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
}
.hero-eyebrow {
  font-size: 24px;
  font-weight: 700;
  color: #e5b567;
  letter-spacing: 0.12em;
  margin-bottom: 10px;
}
.hero-title {
  font-size: 56px;
  font-weight: 800;
  color: #f6f8fb;
  line-height: 1.12;
  letter-spacing: 0.01em;
}
.hero-sub {
  font-size: 25px;
  font-weight: 500;
  color: #849bb1;
  margin-top: 10px;
}
.hero-watermark {
  font-family: 'JetBrains Mono', 'Inter', monospace;
  font-size: 138px;
  font-weight: 800;
  line-height: 0.9;
  color: rgba(139, 165, 190, 0.17);
  letter-spacing: -0.04em;
}
.stage {
  position: absolute;
  left: 68px;
  right: 68px;
  top: 298px;
  bottom: 340px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.panel {
  background: rgba(15, 29, 43, 0.92);
  border: 1.5px solid rgba(139, 165, 190, 0.24);
  border-radius: 22px;
  padding: 32px 36px;
  box-shadow: 0 22px 48px rgba(0, 0, 0, 0.42);
  position: relative;
}
.panel-gold-top {
  border-top: 3px solid #e5b567;
}
.panel-red-top {
  border-top: 3px solid #e85d56;
}
.sub-panel {
  background: rgba(9, 19, 29, 0.85);
  border: 1px solid rgba(139, 165, 190, 0.18);
  border-radius: 16px;
  padding: 22px 26px;
}
.gold { color: #e5b567; }
.teal { color: #35c08a; }
.coral { color: #f0655e; }
.steel { color: #849bb1; }
.mono { font-family: 'JetBrains Mono', 'Inter', monospace; }
.tag {
  display: inline-flex;
  align-items: center;
  padding: 6px 16px;
  border-radius: 8px;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.04em;
}
.tag-gold { background: rgba(229, 181, 103, 0.16); color: #e5b567; border: 1px solid rgba(229, 181, 103, 0.35); }
.tag-coral { background: rgba(240, 101, 94, 0.16); color: #ff7b74; border: 1px solid rgba(240, 101, 94, 0.38); }
.tag-teal { background: rgba(53, 192, 138, 0.16); color: #4ade9e; border: 1px solid rgba(53, 192, 138, 0.35); }
.tag-steel { background: rgba(139, 165, 190, 0.14); color: #b7c8d8; border: 1px solid rgba(139, 165, 190, 0.24); }
.micro-note {
  text-align: right;
  font-size: 20px;
  color: #5b7287;
  margin-top: 12px;
  letter-spacing: 0.04em;
}
.bottom-rail {
  position: absolute;
  left: 68px;
  right: 68px;
  bottom: 52px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.timecode {
  text-align: right;
  font-family: 'JetBrains Mono', monospace;
  font-size: 20px;
  color: #7c93a8;
  margin-top: 2px;
}
.beat {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 22px;
}
"""

def write_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# ---------------------------------------------------------
# 0. COVER INTRO (0.00 -> 0.60s)
# ---------------------------------------------------------
cover_html = f"""<template>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    #root {{ position: absolute; inset: 0; width: 1080px; height: 1440px; overflow: hidden; background: #070e15; }}
    #cover-wrap {{ position: absolute; inset: 0; }}
    #cover-img {{ width: 1080px; height: 1440px; object-fit: cover; display: block; }}
  </style>
  <div id="root" data-composition-id="cover" data-width="1080" data-height="1440">
    <div id="cover-wrap" class="clip" data-start="0" data-duration="{COVER_DUR}">
      <img id="cover-img" src="assets/cover.jpg" alt="cover" />
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#cover-img", {{ scale: 1.0, opacity: 1 }}, {{ scale: 1.03, opacity: 0, duration: 0.24, ease: "power2.in" }}, 0.35);
    window.__timelines["cover"] = tl;
  </script>
</template>"""
write_file(os.path.join(COMP_DIR, "cover.html"), cover_html)

# ---------------------------------------------------------
# 1. SCENE 01 — 落差 (45.42s)
# ---------------------------------------------------------
s1_dur = slots[1]["duration"]
scene01_html = f"""<template>
  <style>
    {SHARED_DARK_CSS}
    .split-bar {{ width: 100%; height: 42px; background: #0a1520; border-radius: 10px; border: 1px solid rgba(139,165,190,0.22); overflow: hidden; display: flex; padding: 4px; gap: 4px; }}
    .split-red {{ width: 32px; height: 100%; background: #f0655e; border-radius: 6px; }}
    .split-gold {{ flex: 1; height: 100%; background: linear-gradient(90deg, #c9943d, #e5b567); border-radius: 6px; transform-origin: left center; }}
  </style>
  <div id="root" data-composition-id="scene01" data-width="1080" data-height="1440">
    {chrome_html(1, "昇腾超节点 · 拆账", "第 01 节 · 落差", "100 块流水，只留 1 块 2", "算力整机厂的真实留存结构", slots[1]["start"])}
    <div class="stage">
      <!-- Beat 1: 0 -> 7.2s -->
      <div id="s1-b1" class="clip beat" data-start="0" data-duration="7.3">
        <div id="s1-b1-box" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
            <span class="tag tag-gold">AI 服务器整机 · 每 100 元流水</span>
            <span class="mono steel" style="font-size:22px;">UNIT = 100.0 CNY</span>
          </div>
          <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:26px;">
            <div>
              <div style="font-size:24px;color:#849bb1;margin-bottom:6px;">整机厂最终落袋</div>
              <div class="mono coral" style="font-size:112px;font-weight:800;line-height:1;">1.2<span style="font-size:48px;"> 元</span></div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:24px;color:#849bb1;margin-bottom:6px;">流向上游芯片与零件</div>
              <div class="mono gold" style="font-size:66px;font-weight:800;line-height:1;">98.8<span style="font-size:32px;"> 元</span></div>
            </div>
          </div>
          <div class="split-bar">
            <div id="s1-bar-r" class="split-red"></div>
            <div id="s1-bar-g" class="split-gold"></div>
          </div>
          <div style="display:flex;gap:18px;margin-top:26px;">
            <div class="sub-panel" style="flex:1;border-left:4px solid #f0655e;">
              <div style="font-size:22px;color:#849bb1;">整机端留存比例</div>
              <div class="mono coral" style="font-size:36px;font-weight:800;margin-top:6px;">1.2%</div>
            </div>
            <div class="sub-panel" style="flex:1;border-left:4px solid #e5b567;">
              <div style="font-size:22px;color:#849bb1;">上游分走比例</div>
              <div class="mono gold" style="font-size:36px;font-weight:800;margin-top:6px;">98.8%</div>
            </div>
          </div>
          <div class="micro-note">换算模型 · 按公开中报口径</div>
        </div>
      </div>

      <!-- Beat 2: 7.2 -> 19.6s -->
      <div id="s1-b2" class="clip beat" data-start="7.2" data-duration="12.5">
        <div id="s1-b2-top" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:22px;">
            <span class="tag tag-gold">神州数码 · 上半年昇腾业务</span>
            <span class="mono steel" style="font-size:22px;">H1 实证数据</span>
          </div>
          <div style="display:flex;gap:20px;">
            <div class="sub-panel" style="flex:1;">
              <div style="font-size:24px;color:#849bb1;">算力设备销售流水</div>
              <div class="mono" style="font-size:68px;font-weight:800;margin:10px 0;">65.7<span style="font-size:34px;color:#849bb1;"> 亿</span></div>
              <div class="tag tag-teal" style="font-size:20px;">出货规模翻倍</div>
            </div>
            <div class="sub-panel" style="flex:1;border-color:rgba(240,101,94,0.45);">
              <div style="font-size:24px;color:#849bb1;">最终留存落袋</div>
              <div class="mono coral" style="font-size:68px;font-weight:800;margin:10px 0;">8037<span style="font-size:34px;"> 万</span></div>
              <div class="tag tag-coral" style="font-size:20px;">留存率仅 1.2%</div>
            </div>
          </div>
        </div>
        <div id="s1-b2-bot" class="panel" style="display:flex;align-items:center;justify-content:space-between;padding:28px 36px;border-left:5px solid #f0655e;">
          <div>
            <div style="font-size:24px;color:#849bb1;margin-bottom:6px;">打破流行直觉</div>
            <div style="font-size:36px;font-weight:800;">都说卖算力是“卖铲子”？</div>
          </div>
          <div class="tag tag-coral" style="font-size:26px;padding:12px 22px;">实际只挣组装交付费</div>
        </div>
      </div>

      <!-- Beat 3: 19.6 -> 34.6s -->
      <div id="s1-b3" class="clip beat" data-start="19.6" data-duration="15.0">
        <div id="s1-b3-box" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;">
            <span class="tag tag-gold">AI 服务器内部成本拆解</span>
            <span class="mono steel" style="font-size:20px;">BOM STRUCTURE</span>
          </div>
          <svg width="872" height="390" viewBox="0 0 872 390">
            <!-- Outer thin shell -->
            <rect x="10" y="10" width="852" height="370" rx="20" fill="#09131e" stroke="#47627a" stroke-width="2" stroke-dasharray="10 6"/>
            <text x="32" y="46" font-size="23" font-weight="700" fill="#849bb1">外层：整机厂组装 + 交付 + 总经销服务费（加价空间极薄）</text>
            <!-- Inner core accelerator bay -->
            <rect x="34" y="70" width="804" height="278" rx="16" fill="#102233" stroke="#e5b567" stroke-width="2"/>
            <g>
              <rect id="s1-gpu-1" x="58" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-2" x="155" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-3" x="252" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-4" x="349" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-5" x="446" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-6" x="543" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-7" x="640" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
              <rect id="s1-gpu-8" x="737" y="96" width="76" height="168" rx="10" fill="#16354d" stroke="#e5b567" stroke-width="2.5"/>
            </g>
            <!-- Animated trace bus line -->
            <path id="s1-bus" d="M 96 286 L 775 286" stroke="#35c08a" stroke-width="4" stroke-dasharray="680" stroke-dashoffset="680"/>
            <text x="436" y="326" text-anchor="middle" font-size="28" font-weight="800" fill="#e5b567">核心加速卡 · 吃掉整台服务器绝对大头</text>
          </svg>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:18px;padding-top:16px;border-top:1px solid rgba(139,165,190,0.18);">
            <span style="font-size:26px;color:#849bb1;">流水跟着加速卡出货翻倍</span>
            <span class="coral" style="font-size:28px;font-weight:800;">组装加价层却厚不起来</span>
          </div>
        </div>
      </div>

      <!-- Beat 4: 34.6 -> 45.42s -->
      <div id="s1-b4" class="clip beat" data-start="34.6" data-duration="{round(s1_dur - 34.6, 3)}">
        <div id="s1-b4-head" class="panel" style="text-align:center;padding:28px 36px;border-top:3px solid #e5b567;">
          <div style="font-size:24px;color:#849bb1;margin-bottom:6px;">顺着一台昇腾超节点往里拆</div>
          <div style="font-size:46px;font-weight:800;">剩下的 <span class="mono gold">98.8 元</span> 流向哪里？</div>
        </div>
        <svg width="944" height="72" viewBox="0 0 944 72">
          <path id="s1-tree-1" d="M 472 0 L 472 34 L 156 34 L 156 70" fill="none" stroke="#e5b567" stroke-width="3" stroke-dasharray="450" stroke-dashoffset="450"/>
          <path id="s1-tree-2" d="M 472 0 L 472 70" fill="none" stroke="#e5b567" stroke-width="3" stroke-dasharray="100" stroke-dashoffset="100"/>
          <path id="s1-tree-3" d="M 472 0 L 472 34 L 788 34 L 788 70" fill="none" stroke="#e5b567" stroke-width="3" stroke-dasharray="450" stroke-dashoffset="450"/>
        </svg>
        <div style="display:flex;gap:20px;">
          <div id="s1-p1" class="panel" style="flex:1;padding:28px 22px;text-align:center;border-top:3px solid #35c08a;">
            <div class="mono teal" style="font-size:22px;font-weight:700;">PART 01 · 互联</div>
            <div style="font-size:34px;font-weight:800;margin:12px 0 8px;">224G 铜缆</div>
            <div style="font-size:22px;color:#849bb1;">高频衰减与针脚精度</div>
          </div>
          <div id="s1-p2" class="panel" style="flex:1;padding:28px 22px;text-align:center;border-top:3px solid #e5b567;">
            <div class="mono gold" style="font-size:22px;font-weight:700;">PART 02 · 供电</div>
            <div style="font-size:34px;font-weight:800;margin:12px 0 8px;">70 颗供电芯片</div>
            <div style="font-size:22px;color:#849bb1;">&lt;1V 数百安培稳流</div>
          </div>
          <div id="s1-p3" class="panel" style="flex:1;padding:28px 22px;text-align:center;border-top:3px solid #f0655e;">
            <div class="mono coral" style="font-size:22px;font-weight:700;">PART 03 · 底座</div>
            <div style="font-size:34px;font-weight:800;margin:12px 0 8px;">22 层载板</div>
            <div style="font-size:22px;color:#849bb1;">坏 1 层整块报废</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#prog-active-1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {s1_dur}, ease: "none" }}, 0);
    tl.fromTo("#s1-b1-box", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0.05);
    tl.fromTo("#s1-bar-g", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power3.out" }}, 0.6);
    tl.fromTo("#s1-b2-top", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 7.25);
    tl.fromTo("#s1-b2-bot", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, 13.8);
    tl.fromTo("#s1-b3-box", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 19.65);
    tl.fromTo(["#s1-gpu-1","#s1-gpu-2","#s1-gpu-3","#s1-gpu-4","#s1-gpu-5","#s1-gpu-6","#s1-gpu-7","#s1-gpu-8"],
      {{ opacity: 0.25, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.35, stagger: 0.09, ease: "power2.out" }}, 22.4);
    tl.fromTo("#s1-bus", {{ strokeDashoffset: 680 }}, {{ strokeDashoffset: 0, duration: 1.2, ease: "power2.inOut" }}, 24.5);
    tl.fromTo("#s1-b4-head", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.4 }}, 34.65);
    tl.fromTo(["#s1-tree-1","#s1-tree-2","#s1-tree-3"], {{ strokeDashoffset: 450 }}, {{ strokeDashoffset: 0, duration: 0.7, ease: "power2.out" }}, 37.8);
    tl.fromTo("#s1-p1", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, 38.4);
    tl.fromTo("#s1-p2", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, 39.0);
    tl.fromTo("#s1-p3", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, 39.6);
    window.__timelines["scene01"] = tl;
  </script>
</template>"""
write_file(os.path.join(COMP_DIR, "scene01.html"), scene01_html)

# ---------------------------------------------------------
# 2. SCENE 02 — 三道物理死关 (65.868s)
# ---------------------------------------------------------
s2_dur = slots[2]["duration"]
# 70 DrMOS matrix on dark PCB (14x5 = 70)
drmos_cells = []
for r in range(5):
    for c in range(14):
        x = 24 + c * 58
        y = 22 + r * 34
        col = "#e5b567" if (r == 2 and c in (5, 6, 7, 8)) else "#35c08a"
        drmos_cells.append(f'<rect class="drmos-chip" x="{x}" y="{y}" width="44" height="22" rx="4" fill="{col}" fill-opacity="0.88"/>')
drmos_svg = "".join(drmos_cells)

# 22-layer ABF substrate stack (with layer 14 flashing coral-red)
abf_layers = []
for idx in range(22):
    y = 24 + idx * 14
    is_bad = (idx == 13)
    fill = "#f0655e" if is_bad else ("#264866" if idx % 2 == 0 else "#1c364d")
    stroke = "#ff9a94" if is_bad else "#476e8f"
    cid = 'id="s2-bad-layer"' if is_bad else 'class="abf-ok"'
    abf_layers.append(f'<rect {cid} x="70" y="{y}" width="560" height="10" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
abf_svg = "".join(abf_layers)

# 8192-card cluster nodes (16x4 = 64 mini rack blocks)
cluster_nodes = []
for r in range(4):
    for c in range(16):
        x = 28 + c * 50
        y = 22 + r * 42
        col = "#e5b567" if (r + c) % 5 == 0 else "#2a5678"
        cluster_nodes.append(f'<rect x="{x}" y="{y}" width="38" height="28" rx="4" fill="{col}" fill-opacity="0.85"/>')
cluster_svg = "".join(cluster_nodes)

scene02_html = f"""<template>
  <style>
    {SHARED_DARK_CSS}
  </style>
  <div id="root" data-composition-id="scene02" data-width="1080" data-height="1440">
    {chrome_html(2, "硬件工程拆解", "第 02 节 · 物理死关", "三样看不见的硬零件", "昇腾超节点里真正卡住交付的三道门槛", slots[2]["start"])}
    <div class="stage">
      <!-- Beat 1: 0 -> 8.5s -->
      <div id="s2-b1" class="clip beat" data-start="0" data-duration="8.55">
        <div id="s2-b1-box" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;">
            <span class="tag tag-gold">华为 ATLAS 950 超节点架构</span>
            <span class="mono teal" style="font-size:22px;">INTERCONNECT CLUSTER</span>
          </div>
          <div style="display:flex;align-items:baseline;gap:20px;margin-bottom:20px;">
            <span class="mono gold" style="font-size:102px;font-weight:800;line-height:1;">8192</span>
            <span style="font-size:38px;font-weight:700;">张加速卡连成一台大机器</span>
          </div>
          <svg width="872" height="196" viewBox="0 0 872 196" style="background:#08121c;border-radius:14px;border:1px solid rgba(139,165,190,0.2);">
            {cluster_svg}
          </svg>
          <div style="display:flex;gap:14px;margin-top:22px;">
            <span class="tag tag-teal">01 · 224G 铜缆</span>
            <span class="tag tag-gold">02 · 70 颗供电芯片</span>
            <span class="tag tag-coral">03 · 22 层封装载板</span>
          </div>
        </div>
      </div>

      <!-- Beat 2: 8.5 -> 25.3s: 224G Oscilloscope -->
      <div id="s2-b2" class="clip beat" data-start="8.5" data-duration="16.8">
        <div id="s2-b2-box" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
            <span class="tag tag-teal">物理死关 01 · 高速铜缆</span>
            <span class="mono steel" style="font-size:22px;">112G → 224G / LANE</span>
          </div>
          <svg width="872" height="320" viewBox="0 0 872 320">
            <!-- 112G oscilloscope -->
            <rect x="0" y="6" width="872" height="136" rx="16" fill="#091521" stroke="rgba(53,192,138,0.4)" stroke-width="1.5"/>
            <text x="24" y="48" font-size="24" font-weight="700" fill="#4ade9e">112G 单通道 · 信号清晰稳定</text>
            <text x="24" y="84" font-size="20" fill="#849bb1">短距 0.3~2m 用铜缆 · 省光电转换</text>
            <path id="s2-wave-112" d="M 445 74 Q 478 24, 511 74 T 577 74 T 643 74 T 709 74 T 775 74 T 841 74" fill="none" stroke="#35c08a" stroke-width="5" stroke-linecap="round" stroke-dasharray="600" stroke-dashoffset="600"/>

            <!-- 224G oscilloscope -->
            <rect x="0" y="164" width="872" height="148" rx="16" fill="#181016" stroke="rgba(240,101,94,0.5)" stroke-width="1.5"/>
            <text x="24" y="206" font-size="24" font-weight="700" fill="#ff7b74">224G 频率翻倍 · 铜线衰减加快</text>
            <text x="24" y="244" font-size="20" fill="#c79ea2">针脚间距 / 阻抗差一点 → 数据传错</text>
            <path id="s2-wave-224" d="M 445 232 Q 460 184, 475 232 T 505 232 T 535 232 T 565 232 Q 580 206, 595 232 T 625 232 Q 640 218, 655 232 T 685 232 Q 700 224, 715 232 L 845 232" fill="none" stroke="#f0655e" stroke-width="5" stroke-linecap="round" stroke-dasharray="700" stroke-dashoffset="700"/>
          </svg>
          <div style="display:flex;gap:16px;margin-top:20px;">
            <div class="sub-panel" style="flex:1;"><div style="font-size:21px;color:#849bb1;">机柜短距</div><div style="font-size:28px;font-weight:800;margin-top:4px;">铜缆比光纤更省电</div></div>
            <div class="sub-panel" style="flex:1;border-left:4px solid #f0655e;"><div style="font-size:21px;color:#849bb1;">核心卡点</div><div class="coral" style="font-size:28px;font-weight:800;margin-top:4px;">224G 良率与精度</div></div>
          </div>
          <div class="micro-note">信号衰减示意模型 · 物理约束</div>
        </div>
      </div>

      <!-- Beat 3: 25.3 -> 48.0s: 快充头 vs 70颗供电芯片 -->
      <div id="s2-b3" class="clip beat" data-start="25.3" data-duration="22.8">
        <div id="s2-b3-top" class="panel" style="display:flex;align-items:center;justify-content:space-between;padding:24px 32px;">
          <div>
            <span class="tag tag-steel" style="margin-bottom:8px;">生活类比 · 手机快充头</span>
            <div style="font-size:28px;font-weight:700;">降压漏电变成热 → 烫了顶多<span class="gold">充得慢点</span></div>
          </div>
          <span class="tag tag-coral" id="s2-half-warn" style="font-size:23px;">比喻只对一半</span>
        </div>
        <div id="s2-b3-main" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;">
            <span class="tag tag-gold">物理死关 02 · 板卡 70 颗供电芯片</span>
            <span class="mono gold" style="font-size:24px;font-weight:800;">&lt; 1V · 数百安培</span>
          </div>
          <svg width="872" height="200" viewBox="0 0 872 200" style="background:#08121c;border-radius:14px;border:1px solid rgba(229,181,103,0.3);">
            {drmos_svg}
          </svg>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:18px;">
            <span style="font-size:24px;color:#849bb1;">1 秒钟电流忽大忽小 · 每块板贴 70 颗</span>
            <span class="coral" style="font-size:26px;font-weight:800;">稳不住 → 整张卡直接算错</span>
          </div>
        </div>
      </div>

      <!-- Beat 4: 48.0 -> 65.868s: 22层千层饼载板 -->
      <div id="s2-b4" class="clip beat" data-start="48.0" data-duration="{round(s2_dur - 48.0, 3)}">
        <div id="s2-b4-box" class="panel panel-red-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
            <span class="tag tag-coral">物理死关 03 · 22 层封装载板</span>
            <span class="mono steel" style="font-size:22px;">22-LAYER ABF SUBSTRATE</span>
          </div>
          <div style="font-size:25px;color:#849bb1;margin-bottom:14px;">芯片底下几万个微米级焊点 · 像把 22 层千层饼压在一起</div>
          <svg width="872" height="346" viewBox="0 0 872 346" style="background:#08121c;border-radius:14px;border:1px solid rgba(139,165,190,0.2);">
            {abf_svg}
            <line id="s2-err-line" x1="635" y1="211" x2="700" y2="211" stroke="#f0655e" stroke-width="3" stroke-dasharray="80" stroke-dashoffset="80"/>
            <text x="710" y="219" font-size="24" font-weight="800" fill="#ff7b74">坏 1 层</text>
          </svg>
          <div id="s2-scrap-bar" class="sub-panel" style="margin-top:18px;border-left:5px solid #f0655e;display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:28px;font-weight:800;">22 层只要坏了其中 1 层</span>
            <span class="tag tag-coral" style="font-size:26px;">整块直接进废品桶</span>
          </div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#prog-active-2", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {s2_dur}, ease: "none" }}, 0);
    tl.fromTo("#s2-b1-box", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0.05);
    tl.fromTo("#s2-b2-box", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 8.55);
    tl.fromTo("#s2-wave-112", {{ strokeDashoffset: 600 }}, {{ strokeDashoffset: 0, duration: 1.4, ease: "power2.out" }}, 11.2);
    tl.fromTo("#s2-wave-224", {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: 1.6, ease: "power2.out" }}, 15.5);
    tl.fromTo("#s2-b3-top", {{ opacity: 0, y: 22 }}, {{ opacity: 1, y: 0, duration: 0.4 }}, 25.35);
    tl.fromTo("#s2-b3-main", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 32.5);
    tl.fromTo("#s2-half-warn", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, 37.1);
    tl.fromTo(".drmos-chip", {{ opacity: 0.15 }}, {{ opacity: 1, duration: 0.2, stagger: 0.015 }}, 39.2);
    tl.fromTo("#s2-b4-box", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 48.05);
    tl.fromTo("#s2-err-line", {{ strokeDashoffset: 80 }}, {{ strokeDashoffset: 0, duration: 0.4 }}, 58.8);
    tl.fromTo("#s2-scrap-bar", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power2.out" }}, 59.0);
    window.__timelines["scene02"] = tl;
  </script>
</template>"""
write_file(os.path.join(COMP_DIR, "scene02.html"), scene02_html)

# ---------------------------------------------------------
# 3. SCENE 03 — 算账 (40.884s)
# ---------------------------------------------------------
s3_dur = slots[3]["duration"]
scene03_html = f"""<template>
  <style>
    {SHARED_DARK_CSS}
    .calc-row {{
      background: rgba(15, 29, 43, 0.94);
      border: 1px solid rgba(139, 165, 190, 0.22);
      border-left: 5px solid #e5b567;
      border-radius: 18px;
      padding: 22px 30px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .calc-row.alert {{
      border-left-color: #f0655e;
      background: rgba(34, 18, 22, 0.92);
      border-color: rgba(240, 101, 94, 0.35);
    }}
  </style>
  <div id="root" data-composition-id="scene03" data-width="1080" data-height="1440">
    {chrome_html(3, "可复算工程账", "第 03 节 · 算账", "一台超节点的硬件总账", "所有参数给全，拿起计算器就能自己核一遍", slots[3]["start"])}
    <div class="stage" style="gap:18px;">
      <div id="s3-r1" class="calc-row">
        <div>
          <div class="mono gold" style="font-size:20px;font-weight:700;">01 · 机柜规模</div>
          <div style="font-size:28px;color:#b8c8d8;margin-top:4px;">8192 张卡 ÷ 64 张 / 柜</div>
        </div>
        <div class="mono gold" style="font-size:48px;font-weight:800;">128 <span style="font-size:26px;">个机柜</span></div>
      </div>

      <div id="s3-r2" class="calc-row">
        <div>
          <div class="mono teal" style="font-size:20px;font-weight:700;">02 · 供电芯片用量（保守按 70 颗算）</div>
          <div style="font-size:28px;color:#b8c8d8;margin-top:4px;">8192 张卡 × 70 颗 / 卡</div>
        </div>
        <div class="mono teal" style="font-size:48px;font-weight:800;">57 万+ <span style="font-size:26px;">颗</span></div>
      </div>

      <div id="s3-r3" class="calc-row">
        <div>
          <div class="mono steel" style="font-size:20px;font-weight:700;">03 · 底层 22 层转接板</div>
          <div style="font-size:28px;color:#b8c8d8;margin-top:4px;">每张卡底下垫 1 块 22 层载板</div>
        </div>
        <div class="mono" style="font-size:44px;font-weight:800;">8192 <span style="font-size:26px;color:#849bb1;">块</span></div>
      </div>

      <div id="s3-r4" class="calc-row alert">
        <div>
          <div class="mono coral" style="font-size:20px;font-weight:700;">04 · 散热液冷红线（风扇吹不动）</div>
          <div style="font-size:26px;color:#f3c4c2;margin-top:4px;">冷却液冷热交替 · 接头只要渗出 1 滴</div>
        </div>
        <div class="mono coral" style="font-size:40px;font-weight:800;">泡坏几百万/柜</div>
      </div>

      <div id="s3-q" class="panel" style="text-align:center;padding:26px 32px;border:1.5px solid #e5b567;background:rgba(229,181,103,0.10);">
        <div style="font-size:34px;font-weight:800;color:#f6f8fb;">把这四笔账加一起：卖服务器拼的还是“拧螺丝”吗？</div>
      </div>
      <div class="micro-note">工程参数核算 · 非财务预测</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#prog-active-3", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {s3_dur}, ease: "none" }}, 0);
    tl.fromTo("#s3-r1", {{ opacity: 0, x: -36 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, 4.2);
    tl.fromTo("#s3-r2", {{ opacity: 0, x: -36 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, 10.9);
    tl.fromTo("#s3-r3", {{ opacity: 0, x: -36 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, 18.5);
    tl.fromTo("#s3-r4", {{ opacity: 0, x: -36 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, 22.5);
    tl.fromTo("#s3-q", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.4)" }}, 35.5);
    window.__timelines["scene03"] = tl;
  </script>
</template>"""
write_file(os.path.join(COMP_DIR, "scene03.html"), scene03_html)

# ---------------------------------------------------------
# 4. SCENE 04 — 良率与折旧 (43.86s)
# ---------------------------------------------------------
s4_dur = slots[4]["duration"]
y_cells = []
for idx in range(100):
    r = idx // 20
    c = idx % 20
    x = 26 + c * 41
    y = 18 + r * 36
    is_fail = (idx >= 90)
    fill = "#f0655e" if is_fail else "#35c08a"
    cls = "y-fail" if is_fail else "y-ok"
    y_cells.append(f'<rect class="{cls}" x="{x}" y="{y}" width="30" height="24" rx="5" fill="{fill}"/>')
y_grid_svg = "".join(y_cells)

scene04_html = f"""<template>
  <style>
    {SHARED_DARK_CSS}
    .p-track {{ width: 100%; height: 22px; background: #08121c; border-radius: 11px; border: 1px solid rgba(139,165,190,0.2); overflow: hidden; margin-top: 12px; }}
    .p-fill {{ height: 100%; border-radius: 11px; transform-origin: left center; }}
  </style>
  <div id="root" data-composition-id="scene04" data-width="1080" data-height="1440">
    {chrome_html(4, "产线分水岭", "第 04 节 · 良率", "同做难零件，冷暖两重天", "设备一进厂就算折旧，良率决定谁留得住钱", slots[4]["start"])}
    <div class="stage">
      <!-- Beat 1: 0 -> 14.1s -->
      <div id="s4-b1" class="clip beat" data-start="0" data-duration="14.2">
        <div style="display:flex;gap:20px;">
          <div id="s4-c1" class="panel" style="flex:1;border-top:3px solid #35c08a;text-align:center;">
            <div class="mono teal" style="font-size:20px;">产线状态 A</div>
            <div style="font-size:38px;font-weight:800;margin-top:10px;">已经留住钱</div>
          </div>
          <div id="s4-c2" class="panel" style="flex:1;border-top:3px solid #f0655e;text-align:center;">
            <div class="mono coral" style="font-size:20px;">产线状态 B</div>
            <div style="font-size:38px;font-weight:800;margin-top:10px;">还在往里贴钱</div>
          </div>
        </div>
        <div id="s4-stamp" class="panel panel-gold-top" style="text-align:center;padding:44px 36px;">
          <div class="mono gold" style="font-size:24px;letter-spacing:0.18em;">核心变量 · YIELD RATE</div>
          <div style="font-size:112px;font-weight:900;letter-spacing:0.14em;margin:10px 0;">良 率</div>
          <div style="font-size:30px;color:#b8c8d8;">100 个产品里，能合格交货的有几个</div>
        </div>
      </div>

      <!-- Beat 2: 14.1 -> 28.2s -->
      <div id="s4-b2" class="clip beat" data-start="14.1" data-duration="14.2">
        <div id="s4-b2-box" class="panel panel-gold-top">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
            <span class="tag tag-coral">224G 铜缆产线假设 · 良率少 10 个点</span>
            <span class="mono coral" style="font-size:24px;font-weight:800;">-10% 产出</span>
          </div>
          <svg width="872" height="206" viewBox="0 0 872 206" style="background:#08121c;border-radius:14px;border:1px solid rgba(139,165,190,0.2);">
            {y_grid_svg}
          </svg>
          <div id="s4-fixed" style="display:flex;gap:14px;margin-top:20px;">
            <div class="sub-panel" style="flex:1;text-align:center;border-top:3px solid #f0655e;">
              <div style="font-size:22px;color:#849bb1;">电费</div>
              <div class="mono coral" style="font-size:30px;font-weight:800;margin-top:4px;">100% 照付</div>
            </div>
            <div class="sub-panel" style="flex:1;text-align:center;border-top:3px solid #f0655e;">
              <div style="font-size:22px;color:#849bb1;">人工</div>
              <div class="mono coral" style="font-size:30px;font-weight:800;margin-top:4px;">100% 照付</div>
            </div>
            <div class="sub-panel" style="flex:1;text-align:center;border-top:3px solid #f0655e;">
              <div style="font-size:22px;color:#849bb1;">设备折旧</div>
              <div class="mono coral" style="font-size:30px;font-weight:800;margin-top:4px;">100% 照算</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Beat 3: 28.1 -> 43.86s -->
      <div id="s4-b3" class="clip beat" data-start="28.1" data-duration="{round(s4_dur - 28.1, 3)}">
        <div id="s4-p1" class="panel" style="border-left:5px solid #35c08a;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:36px;font-weight:800;">22 层封装载板</span>
            <span class="tag tag-teal">先熬过良率关</span>
          </div>
          <div class="p-track"><div id="s4-bar1" class="p-fill" style="width:88%;background:linear-gradient(90deg,#1e8e62,#35c08a);"></div></div>
          <div style="font-size:24px;color:#849bb1;margin-top:12px;">良率每多出 1 个点 → 单块分摊的设备折旧少一点</div>
        </div>

        <div id="s4-p2" class="panel" style="border-left:5px solid #e5b567;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:36px;font-weight:800;">224G 铜缆 &amp; 供电芯片</span>
            <span class="tag tag-gold">验证中 / 产能爬坡中</span>
          </div>
          <div class="p-track"><div id="s4-bar2" class="p-fill" style="width:42%;background:linear-gradient(90deg,#b8832c,#e5b567);"></div></div>
          <div style="font-size:24px;color:#e5b567;font-weight:700;margin-top:12px;">产线的钱先花了出去 → 交付偏偏还在后面追</div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#prog-active-4", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {s4_dur}, ease: "none" }}, 0);
    tl.fromTo(["#s4-c1","#s4-c2"], {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.4, stagger: 0.15 }}, 0.1);
    tl.fromTo("#s4-stamp", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.4)" }}, 7.0);
    tl.fromTo("#s4-b2-box", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 14.15);
    tl.fromTo(".y-fail", {{ opacity: 0.25, y: -8 }}, {{ opacity: 1, y: 0, duration: 0.25, stagger: 0.04 }}, 18.2);
    tl.fromTo("#s4-fixed", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4 }}, 23.8);
    tl.fromTo("#s4-p1", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.45 }}, 28.15);
    tl.fromTo("#s4-bar1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power2.out" }}, 28.6);
    tl.fromTo("#s4-p2", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.45 }}, 34.5);
    tl.fromTo("#s4-bar2", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power2.out" }}, 35.0);
    window.__timelines["scene04"] = tl;
  </script>
</template>"""
write_file(os.path.join(COMP_DIR, "scene04.html"), scene04_html)

# ---------------------------------------------------------
# 5. SCENE 05 — 封顶 (48.80s)
# ---------------------------------------------------------
s5_dur = slots[5]["duration"]
scene05_html = f"""<template>
  <style>
    {SHARED_DARK_CSS}
    .q-row {{
      background: rgba(15, 29, 43, 0.94);
      border: 1px solid rgba(139, 165, 190, 0.22);
      border-radius: 18px;
      padding: 26px 30px;
      display: flex;
      align-items: center;
      gap: 22px;
    }}
    .q-idx {{
      width: 52px;
      height: 52px;
      border-radius: 12px;
      background: rgba(229, 181, 103, 0.16);
      border: 1.5px solid #e5b567;
      color: #e5b567;
      font-family: 'JetBrains Mono', monospace;
      font-size: 26px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }}
  </style>
  <div id="root" data-composition-id="scene05" data-width="1080" data-height="1440">
    {chrome_html(5, "可复用判断尺子", "第 05 节 · 封顶", "看懂算力大单的三问", "下次再见十几亿合同，用这三把尺子自己核", slots[5]["start"])}
    <div class="stage">
      <!-- Beat 1: 0 -> 22.8s -->
      <div id="s5-b1" class="clip beat" data-start="0" data-duration="22.8">
        <div id="s5-q1" class="q-row">
          <div class="q-idx">01</div>
          <div style="font-size:31px;font-weight:700;line-height:1.35;">这笔流水里，有多少是替芯片过手的 <span class="coral">1 块 2</span>？</div>
        </div>
        <div id="s5-q2" class="q-row">
          <div class="q-idx">02</div>
          <div style="font-size:31px;font-weight:700;line-height:1.35;">它做的零件，走到 <span class="gold">客户验证</span> 还是 <span class="teal">批量交付</span>？</div>
        </div>
        <div id="s5-q3" class="q-row">
          <div class="q-idx">03</div>
          <div style="font-size:31px;font-weight:700;line-height:1.35;">一条新产线的良率，到底爬过 <span class="teal">稳产线</span> 没有？</div>
        </div>
        <div class="micro-note">建议截图保存 · 产业核验清单</div>
      </div>

      <!-- Beat 2: 22.8 -> 36.8s -->
      <div id="s5-b2" class="clip beat" data-start="22.8" data-duration="14.0">
        <div style="display:flex;gap:20px;">
          <div class="panel panel-red-top" style="flex:1;text-align:center;">
            <div class="mono coral" style="font-size:20px;">眼下硬卡点 01</div>
            <div style="font-size:36px;font-weight:800;margin:10px 0 6px;">224G 铜缆</div>
            <div style="font-size:24px;color:#849bb1;">高频信号衰减与良率</div>
          </div>
          <div class="panel panel-gold-top" style="flex:1;text-align:center;">
            <div class="mono gold" style="font-size:20px;">眼下硬卡点 02</div>
            <div style="font-size:36px;font-weight:800;margin:10px 0 6px;">供电芯片</div>
            <div style="font-size:24px;color:#849bb1;">大电流新产能爬坡</div>
          </div>
        </div>
        <div id="s5-quote" class="panel" style="text-align:center;padding:42px 36px;border:1.5px solid #e5b567;background:rgba(229,181,103,0.09);">
          <div style="font-size:46px;font-weight:900;line-height:1.45;">订单买得到入场券，<br/><span class="gold">良率才留得住真钱。</span></div>
          <div id="s5-uline" style="width:420px;height:4px;background:#e5b567;margin:18px auto 0;border-radius:2px;transform-origin:left center;"></div>
        </div>
      </div>

      <!-- Beat 3: 36.8 -> 48.8s -->
      <div id="s5-b3" class="clip beat" data-start="36.8" data-duration="{round(s5_dur - 36.8, 3)}">
        <div id="s5-next" class="panel panel-gold-top" style="padding:36px 40px;">
          <span class="tag tag-gold" style="margin-bottom:16px;">下期我们算</span>
          <div style="font-size:38px;font-weight:800;line-height:1.42;">一台液冷机柜的防漏管路，<br/>成本到底贵在 <span class="gold">胶料</span> 还是 <span class="teal">接头</span>？</div>
        </div>
        <div id="s5-close" class="panel" style="text-align:center;padding:34px 36px;border-left:5px solid #e5b567;">
          <div style="font-size:32px;font-weight:800;color:#e5b567;">关注 · 持续跟踪产业里不声不响的卡点</div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#prog-active-5", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {s5_dur}, ease: "none" }}, 0);
    tl.fromTo("#s5-q1", {{ opacity: 0, x: -34 }}, {{ opacity: 1, x: 0, duration: 0.42, ease: "power3.out" }}, 9.2);
    tl.fromTo("#s5-q2", {{ opacity: 0, x: -34 }}, {{ opacity: 1, x: 0, duration: 0.42, ease: "power3.out" }}, 13.6);
    tl.fromTo("#s5-q3", {{ opacity: 0, x: -34 }}, {{ opacity: 1, x: 0, duration: 0.42, ease: "power3.out" }}, 18.1);
    tl.fromTo("#s5-b2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 22.8);
    tl.fromTo("#s5-quote", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.4)" }}, 33.1);
    tl.fromTo("#s5-uline", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.7, ease: "power2.out" }}, 33.6);
    tl.fromTo("#s5-next", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 36.85);
    tl.fromTo("#s5-close", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 42.7);
    window.__timelines["scene05"] = tl;
  </script>
</template>"""
write_file(os.path.join(COMP_DIR, "scene05.html"), scene05_html)

# ---------------------------------------------------------
# 6. INTEGRATED DARK SUBTITLE BOX (REF1-style left gold accent bar)
# ---------------------------------------------------------
HIGHLIGHT_WORDS = [
    "100 块", "1 块 2", "65.7 亿元", "8037 万元", "98 块 8", "三样", "硬零件",
    "8192 张卡", "三道物理死关", "112G", "224G", "信号频率", "手机快充头",
    "不到 1 伏", "几百安培", "70 颗", "22 层", "千层饼", "坏了其中 1 层",
    "128 个机柜", "57 万颗", "渗出 1 滴", "几百万元", "良率", "少 10 个点",
    "稳产线", "订单买得到入场券", "良率才留得住真钱", "防漏管路", "半只肥猫"
]

def hl(text: str) -> str:
    clean = text.strip().rstrip("。，？！：；")
    for w in HIGHLIGHT_WORDS:
        if w in clean:
            cls = "c-red" if w in ("1 块 2", "8037 万元", "坏了其中 1 层", "渗出 1 滴", "几百万元", "少 10 个点") else "c-gold"
            clean = clean.replace(w, f'<span class="{cls}">{w}</span>', 1)
    return clean

caption_items = []
cid = 0
for seg_idx in range(1, 6):
    seg_offset = slots[seg_idx]["start"] - COVER_DUR
    for b in segs[seg_idx]["boundaries"]:
        txt = b["text"].strip()
        b_start = b["start"]
        b_dur = max(0.2, b["end"] - b["start"])
        parts = [p.strip() for p in re.split(r"[，。？！：；]+", txt) if p.strip()]
        total_chars = sum(len(p) for p in parts) or 1
        local_t = b_start
        for p in parts:
            p_dur = max(0.35, round(b_dur * (len(p) / total_chars), 3))
            abs_start = round(seg_offset + local_t, 3)
            cid += 1
            caption_items.append((cid, abs_start, p_dur, hl(p)))
            local_t += p_dur

for idx in range(len(caption_items) - 1):
    i_id, st, dur, h = caption_items[idx]
    next_st = caption_items[idx + 1][1]
    if st + dur > next_st - 0.02:
        caption_items[idx] = (i_id, st, max(0.25, round(next_st - st - 0.02, 3)), h)

cap_divs = [
    f'    <div id="cap-{i_id}" class="clip cap-wrap" data-start="{st}" data-duration="{dur}"><div class="cap-box">{h}</div></div>'
    for i_id, st, dur, h in caption_items
]

captions_dur = round(TOTAL_DUR - COVER_DUR, 3)
captions_html = f"""<template>
  <style>
    @font-face {{
      font-family: 'PingFangCN';
      src: local('PingFang SC Semibold'), local('PingFangSC-Semibold'), local('Hiragino Sans GB W6');
      font-weight: 700;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    #root {{
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      pointer-events: none;
      font-family: 'Inter', 'PingFangCN', sans-serif;
    }}
    .cap-wrap {{
      position: absolute;
      left: 68px;
      right: 68px;
      bottom: 138px;
      display: flex;
      justify-content: center;
      align-items: center;
    }}
    .cap-box {{
      width: 100%;
      min-height: 118px;
      background: rgba(13, 25, 37, 0.94);
      border: 1.5px solid rgba(139, 165, 190, 0.24);
      border-left: 5px solid #e5b567;
      border-radius: 18px;
      padding: 24px 36px;
      color: #f4f7fa;
      font-size: 38px;
      font-weight: 700;
      line-height: 1.35;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      box-shadow: 0 16px 36px rgba(0, 0, 0, 0.36);
    }}
    .c-gold {{ color: #e5b567; }}
    .c-red {{ color: #ff7b74; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1440" data-no-timeline>
{chr(10).join(cap_divs)}
  </div>
</template>"""
write_file(os.path.join(COMP_DIR, "captions.html"), captions_html)

# ---------------------------------------------------------
# 7. ROOT index.html WITH NORMALIZED -14.5 LUFS VOICE + A-MINOR BGM + MICRO-SFX
# ---------------------------------------------------------
sfx_tags = []
# Scene switch whooshes
for k in range(2, 6):
    sfx_tags.append(f'      <audio id="sfx-whoosh-{k}" class="clip" src="assets/sfx/whoosh.wav" data-start="{slots[k]["start"]}" data-duration="0.35" data-volume="0.35" data-track-index="5"></audio>')
# Key number / verdict dings
ding_times = [
    round(slots[1]["start"] + 0.6, 3),
    round(slots[2]["start"] + 59.0, 3),
    round(slots[3]["start"] + 10.9, 3),
    round(slots[4]["start"] + 7.0, 3),
    round(slots[5]["start"] + 33.1, 3),
]
for idx, dt in enumerate(ding_times, 1):
    sfx_tags.append(f'      <audio id="sfx-ding-{idx}" class="clip" src="assets/sfx/ding.wav" data-start="{dt}" data-duration="0.55" data-volume="0.30" data-track-index="5"></audio>')
# Checklist clicks in Scene 5
for idx, ct in enumerate([9.2, 13.6, 18.1], 1):
    sfx_tags.append(f'      <audio id="sfx-click-{idx}" class="clip" src="assets/sfx/click.wav" data-start="{round(slots[5]["start"] + ct, 3)}" data-duration="0.08" data-volume="0.28" data-track-index="5"></audio>')

index_html = f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1440" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1440px; overflow: hidden; background: #070e15; }}
      #root {{ position: relative; width: 1080px; height: 1440px; overflow: hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL_DUR}" data-width="1080" data-height="1440">
      <!-- Graphics Scenes -->
      <div id="cover" class="clip" data-composition-id="cover" data-composition-src="compositions/cover.html" data-start="0" data-duration="{COVER_DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1440" style="z-index: 2;"></div>
      <div id="scene01" class="clip" data-composition-id="scene01" data-composition-src="compositions/scene01.html" data-start="{slots[1]['start']}" data-duration="{slots[1]['duration']}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1440" style="z-index: 1;"></div>
      <div id="scene02" class="clip" data-composition-id="scene02" data-composition-src="compositions/scene02.html" data-start="{slots[2]['start']}" data-duration="{slots[2]['duration']}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1440" style="z-index: 1;"></div>
      <div id="scene03" class="clip" data-composition-id="scene03" data-composition-src="compositions/scene03.html" data-start="{slots[3]['start']}" data-duration="{slots[3]['duration']}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1440" style="z-index: 1;"></div>
      <div id="scene04" class="clip" data-composition-id="scene04" data-composition-src="compositions/scene04.html" data-start="{slots[4]['start']}" data-duration="{slots[4]['duration']}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1440" style="z-index: 1;"></div>
      <div id="scene05" class="clip" data-composition-id="scene05" data-composition-src="compositions/scene05.html" data-start="{slots[5]['start']}" data-duration="{slots[5]['duration']}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1440" style="z-index: 1;"></div>

      <!-- Integrated Dark Subtitle Box -->
      <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="{COVER_DUR}" data-duration="{captions_dur}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1440" style="z-index: 10;"></div>

      <!-- Normalized -14.5 LUFS Voiceover -->
      <audio id="vo-1" class="clip" src="assets/audio/seg1_norm.mp3" data-start="{slots[1]['start']}" data-duration="{slots[1]['audio_dur']}" data-volume="1" data-track-index="3"></audio>
      <audio id="vo-2" class="clip" src="assets/audio/seg2_norm.mp3" data-start="{slots[2]['start']}" data-duration="{slots[2]['audio_dur']}" data-volume="1" data-track-index="3"></audio>
      <audio id="vo-3" class="clip" src="assets/audio/seg3_norm.mp3" data-start="{slots[3]['start']}" data-duration="{slots[3]['audio_dur']}" data-volume="1" data-track-index="3"></audio>
      <audio id="vo-4" class="clip" src="assets/audio/seg4_norm.mp3" data-start="{slots[4]['start']}" data-duration="{slots[4]['audio_dur']}" data-volume="1" data-track-index="3"></audio>
      <audio id="vo-5" class="clip" src="assets/audio/seg5_norm.mp3" data-start="{slots[5]['start']}" data-duration="{slots[5]['audio_dur']}" data-volume="1" data-track-index="3"></audio>

      <!-- A-Minor Dark Ambient BGM -->
      <audio id="bgm" class="clip" src="assets/audio/bgm_aminor.mp3" data-start="0" data-duration="{TOTAL_DUR}" data-volume="0.22" data-fade-in="1.2" data-fade-out="3.5" data-track-index="4"></audio>

      <!-- Micro-SFX -->
{chr(10).join(sfx_tags)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>"""
write_file(os.path.join(ROOT, "index.html"), index_html)
print("Built V2 Dark Institutional Research Terminal project! Total:", TOTAL_DUR)
