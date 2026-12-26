#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/scaffold_video.py
Zero-boilerplate HyperFrames project scaffolder for short (45-65s) AND long (3-4+ min)
videos across 3:4, 9:16, and 16:9.

Copies pre-built static engine.js + core.js + gsap.min.js + BGM, writes thin
stage.html (28 lines), captions.html (64 lines), cover.html (<=145 lines),
index.html, and per-act starter stubs (act01.js .. actNN.js) from timeline.json.
"""
import argparse
from html import escape
import json
import os
import shutil
import sys

CORE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ASPECTS = {
    "4x3":  (1920, 1440, 100, 100, 100, 1318, 60),
    "3x4":  (1080, 1440, 64, 64, 150, 1168, 50),
    "9x16": (1080, 1920, 64, 148, 210, 1384, 48),
    "16x9": (1920, 1080, 110, 110, 84, 922, 60),
}

STYLE_THEMES = {
    # 7 Industry styles (Feimao / 逻辑黑箱)
    "news-blackgold":    {"bg": "#0B0E14", "accent": "#E6B85C", "danger": "#E11D48", "ink": "#F8FAFC", "cap_bg": "rgba(11,14,20,0.92)", "cap_fg": "#FFFFFF", "cap_hl": "#E6B85C", "bgm": "01-tech-live.mp3", "serif": False},
    "factory-3d":        {"bg": "#F4F6F9", "accent": "#F26419", "danger": "#0EA5E9", "ink": "#161A22", "cap_bg": "rgba(255,255,255,0.96)", "cap_fg": "#141820", "cap_hl": "#F26419", "bgm": "03-inspired.mp3", "serif": False},
    "editorial-collage": {"bg": "#F2ECE0", "accent": "#DC2626", "danger": "#FDE047", "ink": "#1A1917", "cap_bg": "#1A1917", "cap_fg": "#FAF7F0", "cap_hl": "#FDE047", "bgm": "01-tech-live.mp3", "serif": False},
    "physics-sandbox":   {"bg": "#F8F4EC", "accent": "#E85D3F", "danger": "#10B981", "ink": "#1E293B", "cap_bg": "#1E293B", "cap_fg": "#FAF7F0", "cap_hl": "#FBBF24", "bgm": "03-inspired.mp3", "serif": False},
    "exploded-hardware": {"bg": "#F4F6F9", "accent": "#0284C7", "danger": "#D97706", "ink": "#0F172A", "cap_bg": "rgba(255,255,255,0.96)", "cap_fg": "#0F172A", "cap_hl": "#0284C7", "bgm": "01-tech-live.mp3", "serif": False},
    "geo-tactical-map":  {"bg": "#061120", "accent": "#F97316", "danger": "#34D399", "ink": "#F8FAFC", "cap_bg": "rgba(15,23,42,0.92)", "cap_fg": "#F8FAFC", "cap_hl": "#FBBF24", "bgm": "02-the-complex.mp3", "serif": False},
    "boardgame-diorama": {"bg": "#EFE7D8", "accent": "#F27457", "danger": "#F59E0B", "ink": "#3E2C1C", "cap_bg": "#3E2C1C", "cap_fg": "#FFFBF2", "cap_hl": "#FDE68A", "bgm": "03-inspired.mp3", "serif": False},
    # 8 Panghu styles (胖虎的花房)
    "comic-history":          {"bg": "#F1E8D2", "accent": "#D13B27", "danger": "#C88A2E", "ink": "#1F1B18", "cap_bg": "rgba(31,27,24,0.92)", "cap_fg": "#FFFDF7", "cap_hl": "#FDE047", "bgm": "03-inspired.mp3", "serif": True},
    "rubber-hose":            {"bg": "#EAE5D9", "accent": "#1A1A1A", "danger": "#D93829", "ink": "#1A1A1A", "cap_bg": "#1A1A1A", "cap_fg": "#FAF6ED", "cap_hl": "#FDE047", "bgm": "03-inspired.mp3", "serif": True},
    "pixel-rpg":              {"bg": "#181425", "accent": "#FEE761", "danger": "#E43B44", "ink": "#FFFDF7", "cap_bg": "rgba(24,20,37,0.94)", "cap_fg": "#FFFDF7", "cap_hl": "#FEE761", "bgm": "03-inspired.mp3", "serif": False},
    "isometric-picture-book": {"bg": "#F3EBDC", "accent": "#D95D39", "danger": "#2E7D6F", "ink": "#2B2520", "cap_bg": "rgba(43,37,32,0.92)", "cap_fg": "#FFFDF7", "cap_hl": "#FDE68A", "bgm": "03-inspired.mp3", "serif": True},
    "ipad-sketch":            {"bg": "#F3EADB", "accent": "#D96B43", "danger": "#4A7C7E", "ink": "#43362E", "cap_bg": "rgba(67,54,46,0.92)", "cap_fg": "#FFFBF2", "cap_hl": "#FDE68A", "bgm": "03-inspired.mp3", "serif": True},
    "stick-explainer":        {"bg": "#F3F0EA", "accent": "#EB4A2A", "danger": "#24242C", "ink": "#24242C", "cap_bg": "rgba(36,36,44,0.92)", "cap_fg": "#FFFFFF", "cap_hl": "#FF8A65", "bgm": "03-inspired.mp3", "serif": True},
    "marker-paper":           {"bg": "#FAF9F5", "accent": "#D62828", "danger": "#1D4ED8", "ink": "#1C1C1C", "cap_bg": "rgba(28,28,28,0.92)", "cap_fg": "#FFFFFF", "cap_hl": "#FDE047", "bgm": "03-inspired.mp3", "serif": True},
    "sketchnote":             {"bg": "#FBFAF6", "accent": "#E07A2E", "danger": "#2F6F8F", "ink": "#222222", "cap_bg": "rgba(34,34,34,0.92)", "cap_fg": "#FFFFFF", "cap_hl": "#FDE047", "bgm": "03-inspired.mp3", "serif": True},
    # Black-Studio Pro engine (半只肥猫 · 16:9 Cinema)
    "black-studio-cinema":    {"bg": "#000000", "accent": "#F5B94C", "danger": "#FB7185", "ink": "#F8FAFC", "cap_bg": "rgba(0,0,0,0.86)", "cap_fg": "#F8FAFC", "cap_hl": "#38BDF8", "bgm": "05-industrial-cinematic.mp3", "serif": False, "is3d": False, "cinema": True},
}


def write_stage_html(path: str, w: int, h: int, bg: str, serif: bool, is3d: bool = False, is_cinema: bool = False, outro_start: float = 0.0, has_outro_video: bool = False):
    font_css = (
        '@font-face { font-family: "CJKDisplay"; src: local("Songti SC"), local("STSong"), local("PingFang SC"); font-weight: 100 900; }'
        if serif else
        '@font-face { font-family: "CJKDisplay"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"), local("STHeiti"); font-weight: 600 900; } @font-face { font-family: "CJKDisplay"; src: local("PingFang SC Medium"), local("PingFang SC"); font-weight: 500; } @font-face { font-family: "CJKDisplay"; src: local("PingFang SC Regular"), local("PingFang SC"), local("Hiragino Sans GB W3"); font-weight: 100 499; }'
    )
    if is3d:
        html = f"""<template>
  <style>
    {font_css}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: {bg}; }}
    canvas#gl, canvas#hud {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; }}
    canvas#hud {{ pointer-events: none; }}
  </style>
  <div id="root" data-composition-id="stage" data-width="{w}" data-height="{h}">
    <canvas id="gl" width="{w}" height="{h}" data-layout-allow-overflow></canvas>
    <canvas id="hud" width="{w}" height="{h}" data-layout-allow-overflow></canvas>
  </div>
  <script>
    (function () {{
      const gl = document.getElementById("gl");
      const hud = document.getElementById("hud");
      let sceneCtrl = null;
      function ensureInit() {{
        if (!sceneCtrl && window.__INIT_3D_STAGE) sceneCtrl = window.__INIT_3D_STAGE(gl, hud);
        return sceneCtrl;
      }}
      function render(t) {{
        const ctrl = ensureInit();
        if (ctrl && ctrl.renderAt) ctrl.renderAt(t);
      }}
      window.addEventListener("hf-seek", function (e) {{ render(e.detail.time); }});
      render(0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["stage"] = gsap.timeline({{ paused: true }});
    }})();
  </script>
</template>
"""
        open(path, "w", encoding="utf-8").write(html)
        return
    html = f"""<template>
  <style>
    {font_css}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: {bg}; }}
    canvas#c {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; }}
  </style>
  <div id="root" data-composition-id="stage" data-width="{w}" data-height="{h}">
    <canvas id="c" width="{w}" height="{h}" data-layout-allow-overflow></canvas>
  </div>
  <script>
    (function () {{
      const c = document.getElementById("c");
      const g = c.getContext("2d");
      function render(t) {{
        if (window.STUDIO && window.STUDIO.setTime) window.STUDIO.setTime(t);
        {f'if (t >= {outro_start:.2f}) {{ g.clearRect(0, 0, c.width, c.height); return; }}' if (is_cinema and outro_start > 0 and has_outro_video) else (f'if (t >= {outro_start:.2f} && window.STUDIO && window.STUDIO.renderLockedOutro) {{ window.STUDIO.renderLockedOutro(g, t - {outro_start:.2f}); return; }}' if (is_cinema and outro_start > 0) else '')}
        if (window.__STUDIO_ACTS && window.__STUDIO_ACTS.length) {{
          const acts = window.__STUDIO_ACTS;
          let active = acts[acts.length - 1];
          for (let i = 0; i < acts.length; i++) {{ if (t < acts[i].end) {{ active = acts[i]; break; }} }}
          if (active && active.draw) active.draw(g, t);
        }} else if (window.VFX && window.VFX.renderFrame) {{
          window.VFX.renderFrame(g, t);
        }}
      }}
      window.addEventListener("hf-seek", function (e) {{ render(e.detail.time); }});
      render(0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["stage"] = gsap.timeline({{ paused: true }});
    }})();
  </script>
</template>
"""
    open(path, "w", encoding="utf-8").write(html)


def write_captions_html(path: str, w: int, h: int, safe_l: int, safe_r: int, cap_y: int, cap_fs: int, th: dict, is3d: bool = False, mobile=False):
    cap_w = w - safe_l - safe_r
    if is3d and w > h:
        is_light = th.get("light", False)
        scrim_bg = (
            "linear-gradient(to top, rgba(239, 243, 248, 0.78) 0%, rgba(239, 243, 248, 0.28) 58%, rgba(239, 243, 248, 0.0) 100%)"
            if is_light else
            "linear-gradient(to top, rgba(0, 0, 0, 0.58) 0%, rgba(0, 0, 0, 0.22) 55%, rgba(0, 0, 0, 0.0) 100%)"
        )
        fg_col = "#141820" if is_light else "#FFFFFF"
        stroke_css = (
            "-webkit-text-stroke: 1.2px rgba(255, 255, 255, 0.88); paint-order: stroke fill;"
            if is_light else
            "-webkit-text-stroke: 1.6px rgba(0, 0, 0, 0.82); paint-order: stroke fill;"
        )
        txt_shadow = (
            "0 2px 12px rgba(255, 255, 255, 0.94), 0 1px 3px rgba(255, 255, 255, 0.95)"
            if is_light else
            "0 2px 12px rgba(0, 0, 0, 0.92), 0 1px 3px rgba(0, 0, 0, 0.98)"
        )
        hl_col = "#0F172A" if is_light else "#FFFFFF"
        # 16:9 Mobile-Gold Frameless Subtitles: PingFang SC Medium (500), 60px, crisp mobile feed readability & zero 800/900 bloat
        html = f"""<template>
  <style>
    @font-face {{ font-family: "CapFont"; src: local("PingFang SC Medium"), local("PingFang SC"), local("Hiragino Sans GB W3"); font-weight: 100 599; }}
    @font-face {{ font-family: "CapFont"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"); font-weight: 600 900; }}
    #cap-root {{ position: absolute; inset: 0; overflow: hidden; pointer-events: none; font-family: "CapFont", sans-serif; }}
    .cap-scrim {{
      position: absolute; left: 0; right: 0; bottom: 0; height: 124px;
      background: {scrim_bg};
      opacity: 0;
    }}
    .cap-scrim.show {{ opacity: 1; }}
    .cap-wrap {{ position: absolute; left: {safe_l}px; top: 946px; width: {cap_w}px; height: 92px; display: flex; align-items: center; justify-content: center; }}
    .cap-box {{
      display: none; padding: 0 18px;
      background: transparent; border: none; box-shadow: none;
      color: {fg_col};
      font-size: {60 if mobile else 54}px; font-weight: 500; line-height: 1.24;
      letter-spacing: 1.5px; white-space: nowrap; text-align: center;
      {stroke_css}
      text-shadow: {txt_shadow};
    }}
    .cap-box.show {{ display: inline-block; }}
    .cap-box .hl {{ color: {hl_col}; font-weight: 600; }}
  </style>
  <div id="cap-root" data-composition-id="captions" data-width="{w}" data-height="{h}">
    <div id="scrim" class="cap-scrim"></div>
    <div class="cap-wrap"><div id="cap" class="cap-box"></div></div>
  </div>
  <script>
    (function () {{
      const el = document.getElementById("cap");
      const sc = document.getElementById("scrim");
      function seek(t) {{
        const lines = window.__CAPTIONS || [];
        let lo = 0, hi = lines.length - 1, html = "";
        while (lo <= hi) {{
          const mid = (lo + hi) >> 1;
          if (t < lines[mid][0]) hi = mid - 1;
          else if (t >= lines[mid][1]) lo = mid + 1;
          else {{ html = lines[mid][2]; break; }}
        }}
        if (html) {{ el.innerHTML = html; el.classList.add("show"); sc.classList.add("show"); }}
        else {{ el.innerHTML = ""; el.classList.remove("show"); sc.classList.remove("show"); }}
      }}
      window.addEventListener("hf-seek", function (e) {{ seek(e.detail.time); }});
      seek(0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["captions"] = gsap.timeline({{ paused: true }});
    }})();
  </script>
</template>
"""
        open(path, "w", encoding="utf-8").write(html)
        return
    html = f"""<template>
  <style>
    @font-face {{ font-family: "CapFont"; src: local("PingFang SC Medium"), local("PingFang SC"), local("Hiragino Sans GB W3"); font-weight: 100 599; }}
    @font-face {{ font-family: "CapFont"; src: local("PingFang SC Semibold"), local("Hiragino Sans GB W6"); font-weight: 600 900; }}
    #cap-root {{ position: absolute; inset: 0; overflow: hidden; pointer-events: none; font-family: "CapFont", sans-serif; }}
    .cap-wrap {{ position: absolute; left: {safe_l}px; top: {cap_y}px; width: {cap_w}px; height: 96px; display: flex; align-items: center; justify-content: center; }}
    .cap-box {{
      display: none; padding: 12px 28px; border-radius: 14px;
      background: {th['cap_bg']}; color: {th['cap_fg']};
      border: 1.5px solid rgba(255,255,255,0.12);
      box-shadow: 0 8px 24px rgba(0,0,0,0.22);
      font-size: {cap_fs}px; font-weight: 500; line-height: 1.24;
      letter-spacing: 1px; white-space: nowrap; text-align: center;
    }}
    .cap-box.show {{ display: inline-block; }}
    .cap-box .hl {{ color: {th['cap_hl']}; font-weight: 600; }}
  </style>
  <div id="cap-root" data-composition-id="captions" data-width="{w}" data-height="{h}">
    <div class="cap-wrap"><div id="cap" class="cap-box"></div></div>
  </div>
  <script>
    (function () {{
      const el = document.getElementById("cap");
      function seek(t) {{
        const lines = window.__CAPTIONS || [];
        let lo = 0, hi = lines.length - 1, html = "";
        while (lo <= hi) {{
          const mid = (lo + hi) >> 1;
          if (t < lines[mid][0]) hi = mid - 1;
          else if (t >= lines[mid][1]) lo = mid + 1;
          else {{ html = lines[mid][2]; break; }}
        }}
        if (html) {{ el.innerHTML = html; el.classList.add("show"); }}
        else {{ el.innerHTML = ""; el.classList.remove("show"); }}
      }}
      window.addEventListener("hf-seek", function (e) {{ seek(e.detail.time); }});
      seek(0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["captions"] = gsap.timeline({{ paused: true }});
    }})();
  </script>
</template>
"""
    open(path, "w", encoding="utf-8").write(html)


def write_cover_html(path: str, w: int, h: int, th: dict, profile: str, company: str, title: str, sub: str, series_tag: str = "", series_color: str = "", cover_layout="auto"):
    is_panghu = profile == "panghu"
    is_3d = profile == "feimao-3d" or th.get("is3d", False) or th.get("cinema", False)
    is_feimao_brand = is_3d or profile == "feimao-bef"
    brand_top = "胖虎的花房" if is_panghu else ("半只肥猫" if is_feimao_brand else "逻辑黑箱")
    brand_bot = "趣味商业拆解" if is_panghu else ("硬核拆机" if is_3d else "深度产业拆解")
    if is_3d:
        scol = series_color or th.get("accent", "#F5B94C")
        stag = series_tag or f"{company} 拆解 01"
        parts = [p.strip() for p in title.split("|") if p.strip()]
        l1 = parts[0] if len(parts) > 0 else company
        l2 = parts[1] if len(parts) > 1 else sub
        l3 = parts[2] if len(parts) > 2 else "底层逻辑拆解"
        custom = profile=="feimao-3d"
        hero="cover-hero.jpg" if custom else "nv_cover_macro.jpg"
        extra=""
        if custom:
            if cover_layout!="series" and series_tag:
                raise ValueError("独立封面不套系列标签")
            if len(parts)>2 or len(l1)+len(l2)>16:
                raise ValueError("半只肥猫封面最多两行、合计 16 字，长标题放正文")
            import unicodedata
            def width_em(line):
                return sum(1 if unicodedata.east_asian_width(c) in ("W","F") else .68 for c in line)
            if width_em(l1)*88>678 or width_em(l2)*88>678 or width_em(series_tag)*62>628:
                raise ValueError("主标或系列名超出中心安全区，请减少文字")
            lower_size=min(108,int(678/max(1,width_em(l2))))
            stag=escape(series_tag)
            l1,l2,l3=escape(l1),escape(l2),""
            # Art direction decides placement. No default fake series or third slogan.
            if cover_layout=="auto":
                cover_layout="series" if stag else "negative-space"
            extra="""
    .safe {align-items:center;text-align:center;top:88px}
    .headline {gap:10px}
    .headline > div:empty,.series-tag:empty,.foot-brand {display:none}
    .headline > div {white-space:nowrap;letter-spacing:0}
    .l1 {font-size:88px}
    .l2 {font-size:108px}
    .series-tag {font-size:60px}
    .bg-img {top:0}
"""
            if not l2:
                extra+=".l1 {font-size:"+str(min(108,int(678/max(1,width_em(parts[0] if parts else company)))))+"px}"
            extra+=".l2 {font-size:"+str(lower_size)+"px}"
            if cover_layout=="lower":
                extra+="""
    .safe {top:auto;bottom:108px}
    .top-scrim {display:none}
    .bot-scrim {height:560px;background:linear-gradient(0deg,#000 5%,#000d 56%,transparent)}
"""
            elif cover_layout=="negative-space":
                extra+="""
    .safe {top:126px}
    .top-scrim {height:480px;background:linear-gradient(#000e,transparent)}
    .series-tag {display:none}
"""
        html = f"""<template>
  <style>
    @font-face {{ font-family: "CoverHeavy"; src: local("PingFang SC Heavy"), local("PingFang SC Semibold"), local("Hiragino Sans GB W6"), local("STHeiti"); font-weight: 700 900; }}
    #cv {{ position: absolute; inset: 0; overflow: hidden; font-family: "CoverHeavy", sans-serif; pointer-events: none; background: #000000; }}
    .bg-img {{ position: absolute; left: 0; top: 44px; width: 100%; height: 100%; object-fit: cover; object-position: center bottom; }}
    .top-scrim {{ position: absolute; left: 0; right: 0; top: 0; height: 610px; background: linear-gradient(180deg, rgba(0,0,0,0.98) 0%, rgba(0,0,0,0.92) 56%, rgba(0,0,0,0.42) 82%, rgba(0,0,0,0.0) 100%); }}
    .bot-scrim {{ position: absolute; left: 0; right: 0; bottom: 0; height: 135px; background: linear-gradient(0deg, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.0) 100%); }}
    .safe {{ position: absolute; left: 621px; top: 82px; width: 678px; display: flex; flex-direction: column; align-items: flex-start; text-align: left; }}
    .series-tag {{ display: inline-block; background: {scol}; color: #05070A; font-size: 31px; font-weight: 900; line-height: 1.0; letter-spacing: 1.5px; padding: 11px 22px; border-radius: 5px; margin-bottom: 34px; -webkit-text-stroke: 0.6px #05070A; box-shadow: 0 6px 22px {scol}59; }}
    .headline {{ display: flex; flex-direction: column; gap: 16px; letter-spacing: 1px; }}
    .l1, .l3 {{ font-size: 76px; font-weight: 900; line-height: 1.12; color: #FFFFFF; -webkit-text-stroke: 1.4px #FFFFFF; text-shadow: 0 10px 28px rgba(0,0,0,0.94); }}
    .l2 {{ font-size: 102px; font-weight: 900; line-height: 1.08; color: {scol}; -webkit-text-stroke: 2.0px {scol}; text-shadow: 0 0 32px {scol}6B, 0 10px 28px rgba(0,0,0,0.95); }}
    .foot-brand {{ position: absolute; left: 555px; width: 810px; bottom: 34px; text-align: center; font-size: 22px; font-weight: 700; letter-spacing: 4px; color: rgba(226, 232, 240, 0.62); text-shadow: 0 2px 10px rgba(0,0,0,0.95); }}
    {extra}
  </style>
  <div id="cv" data-composition-id="cover" data-width="{w}" data-height="{h}">
    <img class="bg-img" src="assets/img/{hero}" alt="" />
    <div class="top-scrim"></div>
    <div class="bot-scrim"></div>
    <div class="safe">
      <div class="series-tag">{stag}</div>
      <div class="headline">
        <div class="l1">{l1}</div>
        <div class="l2">{l2}</div>
        <div class="l3">{l3}</div>
      </div>
    </div>
    <div class="foot-brand">—— {brand_top} · {brand_bot} ——</div>
  </div>
  <script>
    (function () {{
      const cv = document.getElementById("cv");
      window.addEventListener("hf-seek", function (e) {{
        const t = e.detail.time;
        cv.style.opacity = t <= 0.55 ? "1" : String(Math.max(0, 1 - (t - 0.55) / 0.35));
      }});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["cover"] = gsap.timeline({{ paused: true }});
    }})();
  </script>
</template>
"""
        open(path, "w", encoding="utf-8").write(html)
        return
    font_face = (
        '@font-face { font-family: "CoverFont"; src: local("Songti SC"), local("STSong"), local("PingFang SC"); font-weight: 100 900; }'
        if th["serif"] else
        '@font-face { font-family: "CoverFont"; src: local("PingFang SC"), local("Hiragino Sans GB"), local("STHeiti"); font-weight: 100 900; }'
    )
    font_fam = '"CoverFont", serif' if th["serif"] else '"CoverFont", sans-serif'
    # Safe box centered for 1:1 / 6:7 / 3:4 / 9:16 / 16:9
    pad_x = 92 if w == 1080 else 160
    safe_top = 210 if h >= 1440 else 110
    safe_bot = 220 if h == 1440 else (420 if h == 1920 else 120)
    title_html = title.replace("|", "<br/>")
    html = f"""<template>
  <style>
    {font_face}
    #cv {{ position: absolute; inset: 0; overflow: hidden; background: {th['bg']}; color: {th['ink']}; font-family: {font_fam}; }}
    .grid {{ position: absolute; inset: 0; opacity: 0.14; background-image: linear-gradient({th['ink']} 1px, transparent 1px), linear-gradient(90deg, {th['ink']} 1px, transparent 1px); background-size: 64px 64px; }}
    .glow {{ position: absolute; left: 50%; top: 48%; width: 820px; height: 820px; transform: translate(-50%,-50%); border-radius: 50%; background: radial-gradient(circle, {th['accent']}33 0%, transparent 68%); }}
    .safe {{ position: absolute; left: {pad_x}px; right: {pad_x}px; top: {safe_top}px; bottom: {safe_bot}px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 34px; }}
    .brand-row {{ display: flex; align-items: center; gap: 14px; font-size: 34px; font-weight: 800; letter-spacing: 3px; opacity: 0.85; }}
    .dot {{ width: 14px; height: 14px; border-radius: 50%; background: {th['accent']}; }}
    .company {{ font-size: 88px; font-weight: 900; line-height: 1.1; color: {th['accent']}; letter-spacing: 4px; padding: 12px 38px; border: 4px solid {th['accent']}; border-radius: 18px; }}
    .title {{ font-size: 108px; font-weight: 900; line-height: 1.16; letter-spacing: 2px; }}
    .sub {{ font-size: 44px; font-weight: 800; line-height: 1.3; padding: 16px 34px; border-radius: 16px; background: {th['cap_bg']}; color: {th['cap_fg']}; }}
    .foot {{ position: absolute; left: {pad_x}px; bottom: 72px; font-size: 30px; font-weight: 800; opacity: 0.56; }}
  </style>
  <div id="cv" data-composition-id="cover" data-width="{w}" data-height="{h}">
    <div class="grid"></div>
    <div class="glow"></div>
    <div class="safe">
      <div class="brand-row"><span class="dot"></span><span>{brand_top}</span></div>
      <div class="company">{company}</div>
      <div class="title">{title_html}</div>
      <div class="sub">{sub}</div>
    </div>
    <div class="foot">{brand_bot}</div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["cover"] = gsap.timeline({{ paused: true }});
  </script>
</template>
"""
    open(path, "w", encoding="utf-8").write(html)


def write_act_stub(path: str, act: dict, idx: int, total_acts: int):
    snippet = act["text"].replace("*/", "").replace("\n", " ")[:180]
    js = f"""// {act['id']}.js | {act['segment']} | {act['start']:.2f}s - {act['end']:.2f}s ({idx}/{total_acts})
// Spoken: {snippet}
(function () {{
  const V = window.VFX;
  const E = V.style;
  V.registerAct({{
    id: "{act['id']}",
    label: "{act['segment']}",
    start: {act['start']:.2f},
    end: {act['end']:.2f},
    transition: "fade",
    draw(ctx, lt, gt, p) {{
      const L = V.layout(ctx);
      if (E && E.drawBackdrop) E.drawBackdrop(ctx, L, lt, gt);
      // TODO: Fill bespoke visual metaphor & beat animations synced to timeline.json (keep file <= 220 lines)
      // 待填充本幕核心视觉。写明主体、动作、起止状态及证据。禁止套卡片或移动静图。
    }}
  }});
}})();
"""
    open(path, "w", encoding="utf-8").write(js)


def main():
    ap = argparse.ArgumentParser(description="Scaffold modular HyperFrames video project")
    ap.add_argument("--proj", required=True)
    ap.add_argument("--profile", choices=["heixiang-bef", "feimao-bef", "feimao-full", "feimao-short", "feimao-3d", "panghu"], required=True)
    ap.add_argument("--style", choices=list(STYLE_THEMES.keys()), required=True)
    ap.add_argument("--aspect", choices=["4x3", "3x4", "9x16", "16x9"], default=None)
    ap.add_argument("--company", default="主体公司名")
    ap.add_argument("--title", default="核心标题|四字两行")
    ap.add_argument("--sub", default=None)
    ap.add_argument("--cover-layout",choices=["auto","series","negative-space","lower"],default="auto")
    ap.add_argument("--series-tag", default="", help="Series column tag e.g. 'AI服务器拆解 01'")
    ap.add_argument("--series-color", default="", help="Series accent hex color e.g. '#F5B94C'")
    ap.add_argument("--acts", type=int, default=0, help="Override act count when no timeline.json")
    ap.add_argument("--duration", type=float, default=60.0)
    ap.add_argument("--overwrite-acts", action="store_true")
    ap.add_argument("--refresh-bef", action="store_true", help="仅在新片副本中刷新已生成的脚手架")
    args = ap.parse_args()
    if args.sub is None:
        args.sub="" if args.profile=="feimao-3d" else "关键反差事实一句"
    if os.path.exists(os.path.join(args.proj,"revision.json")):
        ap.error("已锁局部范围，不得重新装配整个工程")
    tl_path = os.path.join(args.proj,"assets/audio/timeline.json")
    if os.path.exists(tl_path):
        with open(tl_path,encoding="utf-8") as source:
            timing=json.load(source)
            if timing.get("profile") != args.profile:
                ap.error(f"时间轴不属于 {args.profile}，未写入任何工程文件")
        if not timing.get("mock") and "total_duration" in timing:
            from director import check_feimao_length
            try:
                check_feimao_length(args.profile,timing["total_duration"],timeline=True)
            except ValueError as exc:
                ap.error(str(exc))
    if args.profile in ("heixiang-bef", "feimao-bef"):
        if not args.refresh_bef and (args.overwrite_acts or any(
                os.path.exists(os.path.join(args.proj,x))
                for x in ("index.html","assets/core.js","assets/engine.js","base.mp4","final.mp4","compositions/stage.html"))):
            ap.error("保留已有工程。只需刷新脚手架时，在新副本中显式使用 --refresh-bef")

    th = STYLE_THEMES[args.style]
    is_3d = th.get("is3d", False)
    is_feimao = args.profile == "feimao-3d" or is_3d or th.get("cinema", False)
    bef = args.profile in ("heixiang-bef", "feimao-bef")
    if args.profile=="feimao-3d":
        if args.style!="black-studio-cinema" or args.aspect not in (None,"16x9"):
            ap.error("半只肥猫横版只用 black-studio-cinema / 16x9，见 FEIMAO-SIX.md")
        from feimao_review import ROUTES, production_errors, material_review, plan
        from pathlib import Path
        blocked=production_errors(args.proj)
        index=Path(args.proj)/"visual-plan.json"
        if not index.is_file():
            blocked.append("先按 FEIMAO-SIX.md 提交 visual-plan.json 和原图对照")
        else:
            try:
                spec=json.loads(index.read_text())
                shots=spec["shots"]
                if not shots or any(s["route"] not in ROUTES for s in shots):
                    blocked.append("停用旧工艺，请按 FEIMAO-SIX.md 核对分镜")
                else:
                    blocked+=material_review(index.parent,shots)
                    cover=spec['cover']
                    blocked+=plan(index.parent,spec,design=True)[0]
                    if args.cover_layout=="auto":
                        args.cover_layout=cover.get('layout')
                    lines=[part.strip() for part in args.title.split("|") if part.strip()]
                    if len(lines)==1 and args.sub:
                        lines.append(args.sub)
                    if (args.cover_layout!=cover.get("layout") or args.series_tag!=cover.get('series','')
                            or lines!=[item['text'] for item in cover['text']]
                            or cover['image']!='assets/img/cover-hero.jpg'):
                        blocked.append("封面主图、标题、系列或排版与 visual-plan.json 不符")
            except (TypeError,KeyError,ValueError,IndexError,AttributeError):
                blocked.append("visual-plan.json 分镜格式无效")
        if blocked:
            ap.error("\n".join(blocked))
    if is_feimao and not args.profile.startswith("feimao-3d") and not bef:
        ap.error("所选风格会写入半只肥猫署名，请切换至本账号引擎")
    if bef and (is_feimao or args.aspect not in (None, "4x3")):
        sys.exit("BEF 使用 4x3 深度片画布，请选 news-blackgold 等产业引擎")
    if bef:
        args.aspect = "4x3"
    aspect = args.aspect or ("16x9" if is_feimao else ("9x16" if args.profile == "panghu" else "3x4"))
    w, h, safe_l, safe_r, safe_t, cap_y, cap_fs = ASPECTS[aspect]

    proj = args.proj
    os.makedirs(os.path.join(proj, "assets", "audio"), exist_ok=True)
    os.makedirs(os.path.join(proj, "assets", "bgm"), exist_ok=True)
    os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)

    # 1. Copy static vendor + core + engine + BGM
    shutil.copyfile(os.path.join(CORE_DIR, "assets", "vendor", "gsap.min.js"), os.path.join(proj, "assets", "gsap.min.js"))
    shutil.copyfile(os.path.join(CORE_DIR, "engines", "core.js"), os.path.join(proj, "assets", "core.js"))
    extra_scripts = ""
    if is_3d:
        shutil.copyfile(os.path.join(CORE_DIR, "assets", "vendor", "three.min.js"), os.path.join(proj, "assets", "three.min.js"))
        shutil.copyfile(os.path.join(CORE_DIR, "engines", "core3d.js"), os.path.join(proj, "assets", "core3d.js"))
        extra_scripts = '  <script src="assets/three.min.js"></script>\n  <script src="assets/core3d.js"></script>\n'
    if th.get("cinema", False):
        shutil.copyfile(os.path.join(CORE_DIR, "engines", "cinema-webgl.js"), os.path.join(proj, "assets", "cinema-webgl.js"))
        shutil.copyfile(os.path.join(CORE_DIR, "engines", "cinema-v8.js"), os.path.join(proj, "assets", "cinema-v8.js"))
        extra_scripts += '  <script src="assets/cinema-webgl.js"></script>\n  <script src="assets/cinema-v8.js"></script>\n'
        if os.path.exists(os.path.join(proj, "assets", "audio_env.js")):
            extra_scripts += '  <script src="assets/audio_env.js"></script>\n'
        # Auto-copy locked 4s Feimao unified IP + silicon-wafer outro assets
        feimao_brand_dir = os.path.join(CORE_DIR, "brands", "feimao")
        os.makedirs(os.path.join(proj, "assets", "img"), exist_ok=True)
        os.makedirs(os.path.join(proj, "assets", "clips"), exist_ok=True)
        emblem_src = os.path.join(feimao_brand_dir, "emblem_b_wafer_master.jpg")
        outro_wav_src = os.path.join(feimao_brand_dir, "outro_sfx.wav")
        outro_mp4_src = os.path.join(feimao_brand_dir, "feimao_outro_4s.mp4")
        if os.path.exists(emblem_src):
            shutil.copyfile(emblem_src, os.path.join(proj, "assets", "img", "emblem_b_wafer_master.jpg"))
        if os.path.exists(outro_wav_src):
            shutil.copyfile(outro_wav_src, os.path.join(proj, "assets", "audio", "outro_sfx.wav"))
        if os.path.exists(outro_mp4_src):
            shutil.copyfile(outro_mp4_src, os.path.join(proj, "assets", "clips", "feimao_outro_4s.mp4"))

    eng_src = os.path.join(CORE_DIR, "engines", f"{args.style}.js")
    if not os.path.exists(eng_src):
        sys.exit(f"Missing pre-built engine: {eng_src}")
    shutil.copyfile(eng_src, os.path.join(proj, "assets", "engine.js"))

    bgm_file = th["bgm"]
    if args.profile == "panghu":
        bgm_file = "03-inspired.mp3"
    if not bef:
        shutil.copyfile(os.path.join(CORE_DIR, "assets", "bgm", bgm_file), os.path.join(proj, "assets", "bgm", bgm_file))

    # 1b. Bundle BGM beat map (prefer project-computed bgm_beats.json, else pre-extracted cache)
    proj_beats_json = os.path.join(proj, "assets", "audio", "bgm_beats.json")
    bgm_stem = os.path.splitext(bgm_file)[0]
    cached_beats_json = os.path.join(CORE_DIR, "assets", "bgm", "beats", f"{bgm_stem}.json")
    beats_src = proj_beats_json if os.path.exists(proj_beats_json) else (cached_beats_json if os.path.exists(cached_beats_json) else None)
    beats_script_tag = ""
    if beats_src:
        beats_raw = open(beats_src, encoding="utf-8").read().strip()
        open(os.path.join(proj, "assets", "bgm_beats.js"), "w", encoding="utf-8").write(f"window.__BGM_BEATS = {beats_raw};\n")
        beats_script_tag = '  <script src="assets/bgm_beats.js"></script>\n'

    # 2. Load timeline.json or synthesize fallback
    tl_path = os.path.join(proj, "assets", "audio", "timeline.json")
    if os.path.exists(tl_path):
        tl = json.load(open(tl_path, encoding="utf-8"))
        if bef and tl.get("profile") != args.profile:
            sys.exit(f"新建 BEF 底片请用 {args.profile} 时间轴。已有成片可直接用 bef.py 合成")
        total_dur = tl["total_duration"]
        cover_dur = tl["cover_dur"]
        segs = tl["segments"]
        acts = tl["suggested_acts"]
        bgm_vol = tl.get("bgm_vol", 0.13 if args.profile == "panghu" else 0.14)
    else:
        total_dur, cover_dur = args.duration, (0.10 if bef else (0.50 if args.profile=="feimao-3d" else 0.60))
        segs, bgm_vol = [], (0.13 if args.profile == "panghu" else 0.14)
        n = args.acts or 4
        span = (total_dur - cover_dur) / n
        acts = [{"id": f"act{i+1:02d}", "segment": f"Act {i+1}", "start": round(cover_dur + i * span, 2), "end": round(cover_dur + (i + 1) * span, 2), "text": ""} for i in range(n)]

    # Ensure captions.js exists
    cap_js = os.path.join(proj, "assets", "captions.js")
    if not os.path.exists(cap_js):
        open(cap_js, "w", encoding="utf-8").write("window.__CAPTIONS = [];\n")

    # Locked 4.0s outro timing for black-studio-cinema (半只肥猫 v9.0 · unified IP + wafer outro)
    is_cinema = th.get("cinema", False)
    content_dur = total_dur
    has_outro_vid = is_cinema and os.path.exists(os.path.join(proj, "assets", "clips", "feimao_outro_4s.mp4"))
    outro_dur = 4.00 if (has_outro_vid or (is_cinema and os.path.exists(os.path.join(proj, "assets", "img", "emblem_b_wafer_master.jpg")))) else 0.0
    total_dur = round(content_dur + outro_dur, 2)

    # 3. Write thin compositions (zero bloat!)
    write_stage_html(os.path.join(proj, "compositions", "stage.html"), w, h, th["bg"], th["serif"], is3d=is_3d, is_cinema=is_cinema, outro_start=(content_dur if outro_dur > 0 else 0.0), has_outro_video=has_outro_vid)
    write_captions_html(os.path.join(proj, "compositions", "captions.html"), w, h, safe_l, safe_r, cap_y, cap_fs, th, is3d=is_feimao, mobile=args.profile=="feimao-3d")
    write_cover_html(os.path.join(proj, "compositions", "cover.html"), w, h, th, args.profile, args.company, args.title, args.sub, args.series_tag, args.series_color, args.cover_layout)

    # 4. Write starter act stubs
    act_scripts = []
    if bef and os.path.isfile(os.path.join(proj, "assets", "direction.js")):
        act_scripts.append('  <script src="assets/direction.js"></script>')
    if is_cinema:
        # Keep custom preload maps in existing projects. New keys are project-relative paths.
        if os.path.exists(os.path.join(proj, "assets", "studio-core.js")):
            act_scripts.append('  <script src="assets/studio-core.js"></script>')
        images={"feimaoOutro":"assets/img/emblem_b_wafer_master.jpg"}
        plan_path=os.path.join(proj,"visual-plan.json")
        if os.path.isfile(plan_path):
            with open(plan_path,encoding="utf-8") as f:
                for shot in json.load(f)["shots"]:
                    if shot.get("plate"):
                        images[shot["plate"]]=shot["plate"]
        mapping=json.dumps(images).replace("<",r"\u003c")
        act_scripts.append(f'  <script>window.STUDIO.preloadImages({mapping});</script>')
        act_scripts.append('  <script>window.CINEMA_V8.preloadImages({feimaoOutro:"assets/img/emblem_b_wafer_master.jpg"});</script>')
    for idx, act in enumerate(acts, 1):
        apath = os.path.join(proj, "assets", f"{act['id']}.js")
        if args.overwrite_acts or not os.path.exists(apath):
            if is_cinema:
                with open(apath,"w",encoding="utf-8") as f:
                    f.write(f"""(window.__STUDIO_ACTS ||= []).push({{
  start: {act['start']:.6f}, end: {act['end']:.6f},
  draw(g,t) {{
    const S = window.STUDIO;
    S.clearBlack(g);
    // 待填充本幕核心视觉。先验无字原图，再写独立的逐帧机制或接入实拍。
  }}
}});
""")
            else:
                write_act_stub(apath, act, idx, len(acts))
        act_scripts.append(f'  <script src="assets/{act["id"]}.js"></script>')

    # 5. Wire index.html (including optional native HyperFrames overlay / Registry / dotLottie slots)
    overlay_tags = []
    overlays_path = os.path.join(proj, "assets", "overlays.json")
    if os.path.exists(overlays_path):
        try:
            ov_list = json.load(open(overlays_path, encoding="utf-8"))
        except Exception as exc:
            sys.exit(f"Invalid assets/overlays.json: {exc}")
        for idx_ov, ov in enumerate(ov_list):
            ov_id = ov["id"]
            ov_src = ov["src"]
            ov_start = float(ov.get("start", 0))
            ov_dur = float(ov.get("duration", content_dur))
            ov_z = int(ov.get("zIndex", 25))
            ov_track = int(ov.get("trackIndex", 15 + idx_ov))
            ov_vars = ov.get("vars")
            vars_attr = ""
            if ov_vars:
                vars_json = json.dumps(ov_vars, ensure_ascii=False).replace("'", "&#39;")
                vars_attr = f" data-variable-values='{vars_json}'"
            overlay_tags.append(
                f'  <div id="{ov_id}" class="clip" data-composition-id="{ov_id}" data-composition-src="{ov_src}"\n'
                f'       data-track-kind="graphics" data-track-index="{ov_track}" data-start="{ov_start:.2f}" data-duration="{ov_dur:.2f}" data-width="{w}" data-height="{h}" style="z-index:{ov_z};"{vars_attr}></div>'
            )
    overlay_block = ("\n".join(overlay_tags) + "\n") if overlay_tags else ""

    vo_tags = [
        f'  <audio id="vo-{s["id"]}" class="clip" src="{s["file"]}" data-start="{s["start"]:.2f}" data-duration="{s["duration"]:.2f}" data-volume="1" data-track-index="4"></audio>'
        for s in segs
    ]
    bgm_src = "assets/audio/bgm_ducked.mp3" if os.path.exists(os.path.join(proj, "assets", "audio", "bgm_ducked.mp3")) else f"assets/bgm/{bgm_file}"
    sfx_tag = ""
    if os.path.exists(os.path.join(proj, "assets", "audio", "sfx.wav")):
        sfx_tag = f'\n  <audio id="sfx-mix" class="clip" src="assets/audio/sfx.wav" data-start="0" data-duration="{content_dur:.2f}" data-volume="0.65" data-track-index="6"></audio>'
    outro_vid_tag = ""
    if has_outro_vid and outro_dur > 0:
        outro_vid_tag = (
            f'  <video id="feimao-outro-vid" class="clip" src="assets/clips/feimao_outro_4s.mp4"\n'
            f'         data-start="{content_dur:.2f}" data-duration="{outro_dur:.2f}" data-track-index="1"\n'
            f'         style="z-index:5; object-fit:cover;" muted></video>\n'
        )
    outro_tag = ""
    if outro_dur > 0 and os.path.exists(os.path.join(proj, "assets", "audio", "outro_sfx.wav")):
        outro_tag = f'\n  <audio id="outro-sfx" class="clip" src="assets/audio/outro_sfx.wav" data-start="{content_dur:.2f}" data-duration="{outro_dur:.2f}" data-volume="0.85" data-track-index="7"></audio>'

    meta_js = json.dumps({
        "profile": args.profile, "style": args.style, "aspect": aspect,
        "company": args.company, "coverDur": cover_dur, "totalDur": total_dur,
        "brandTop": "胖虎的花房" if args.profile == "panghu" else ("半只肥猫" if (is_feimao or args.profile == "feimao-bef") else "逻辑黑箱"),
        "brandBottom": "" if (args.profile == "panghu" or is_feimao or args.profile == "feimao-bef") else "逻辑黑箱",
    }, ensure_ascii=False)

    # In BEF the final composite adds captions and the half-second cover.
    graphics = "" if bef else f'''  <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html"
       data-track-kind="captions" data-track-index="2" data-start="0" data-duration="{content_dur:.2f}" data-width="{w}" data-height="{h}" style="z-index:50;"></div>
  <div id="cover" class="clip" data-composition-id="cover" data-composition-src="compositions/cover.html"
       data-track-kind="graphics" data-track-index="3" data-start="0" data-duration="{cover_dur:.2f}" data-width="{w}" data-height="{h}" style="z-index:90;"></div>
'''
    music = f'''  <audio id="bgm-main" class="clip" src="{bgm_src}" data-start="0" data-duration="{content_dur:.2f}" data-volume="{bgm_vol}" data-fade-in="0.35" data-fade-out="1.2" data-track-index="5"></audio>'''
    if bef and not os.path.isfile(os.path.join(proj, bgm_src)):
        music = ""
    idx_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>{args.company} · {args.style}</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: {th['bg']}; }}
    #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden; }}
    .clip {{ position: absolute; inset: 0; }}
  </style>
  <script>window.__VIDEO_META = {meta_js};</script>
  <script src="assets/gsap.min.js"></script>
  <script src="assets/core.js"></script>
{beats_script_tag}{extra_scripts}  <script src="assets/engine.js"></script>
  <script src="assets/captions.js"></script>
{chr(10).join(act_scripts)}
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.2f}" data-width="{w}" data-height="{h}">
{outro_vid_tag}  <div id="stage" class="clip" data-composition-id="stage" data-composition-src="compositions/stage.html"
       data-track-kind="graphics" data-track-index="1" data-start="0" data-duration="{total_dur:.2f}" data-width="{w}" data-height="{h}" style="z-index:10;"></div>
{overlay_block}{graphics}{chr(10).join(vo_tags)}
{music}{sfx_tag}{outro_tag}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(idx_html)
    print(f"SCAFFOLDED: {proj} | style={args.style} | {aspect} ({w}x{h}) | {total_dur:.2f}s | {len(acts)} acts")


if __name__ == "__main__":
    main()
