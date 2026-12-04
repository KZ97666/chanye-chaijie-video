# 胖虎的花房 · 4 套全代码电影级手绘引擎规范（Lemo-Opuscar × HyperFrames 融合版）

> **2026-12-03 用户定案 · 纳入「胖虎的花房」高阶手绘武器库**
> 本规范将 `lemomo-ai/lemo-opuscar` 中最契合「胖虎的花房」的 **4 套纯代码 Canvas 2D 物理级手绘引擎** 直接嫁接到现有的 **HyperFrames + 豆包小何女声 + `qc_panghu.py`** 自动化底座上：
> - **零额外视频/生图成本（¥0）**、**零外部依赖膨胀**（无需安装 Python Whisper/Kokoro 或强升 ffmpeg 7）；
> - **横屏 `16:9`（`1920×1080`）与竖屏 `9:16`（`1080×1920`）双画幅通吃**；
> - **100% 隔离主号「半只肥猫」**：4 套全部采用暖白/奶油纸底 + 克制手绘色，零暗黑科技、零黑金顶栏、零等宽代码风。

---

## 一、4 套全代码手绘引擎选型对照表

每套风格的完整原版规范（`STYLE.md`）与可复用 Canvas 2D 引擎源码均已内置在 `references/lemo-styles/` 下，创作前**必须先读对应目录的 `STYLE.md` 与引擎源码**：

| 风格代号 | 中文名 | 内置参考目录 | 核心材质与拿手绝活 | 最适配的胖虎选题 |
|---|---|---|---|---|
| **`ipad-sketch`** | **平板速写讲解** | `references/lemo-styles/ipad-sketch/`（`STYLE.md` + `engine-ref.html`） | 奶油纸底 `#F3EADB` + 颗粒感铅笔线 `#43362E` + **错位套印粉彩色块（Risograph 错版感）** + 干净触控笔跟随绘制 + 双指推拉/旋转整张画布；**先描线后逐笔涂色，绝不画面抖动** | **胖虎旗舰画报风**：消费品拆解（咖啡/奶茶/零食/日用品）、商业故事、16:9 置顶代表作 |
| **`stick-explainer`** | **物理火柴人讲解** | `references/lemo-styles/stick-explainer/`（`STYLE.md` + `full.js` + `engine-ref.html`） | 暖白纸 `#F3F0EA` + 墨线 `#24242C` + **唯一橘红强调色 `#EB4A2A`**；弹簧物理骨骼驱动的连续曲线火柴人，**牵手连成一根曲线、红脉冲沿人链传导、圆环/地球十倍拉远** | **逻辑与传导链天花板**：产业链传导、挤兑/羊群效应、复利倍增、供需链条、人脉网络 |
| **`sketchnote`** | **速写笔记海报** | `references/lemo-styles/sketchnote/`（`STYLE.md` + `engine-ref.html`） | 点阵暖白纸 `#FBFAF6` + **12fps 轻微抖动针管笔** + 灰/黄两支半透明马克笔 `multiply` 叠色 + 镜头跟着笔尖画完一整页，**结尾拉远变成一张完整知识海报** | **全景一图流干货**：行业商业模式全景、三步看懂某门道（结尾帧可直接截作公众号/小红书配图） |
| **`marker-paper`** | **三色马克笔撕纸** | `references/lemo-styles/marker-paper/`（`STYLE.md` + `pen.js` + `film.js`） | 哑光白纸 `#FAF9F5` + 圆头粗马克笔 **黑（结构）/ 蓝（已知）/ 红（结论答案）**，真实墨水重叠加深，一页算完直接 **撕纸翻下一页（Peel 转场）** | **纯算账 / 反常识推导**：成本拆解、账单推演、破除消费误区、一题一页爽感算账 |

> 公共数学与确定性随机工具（`clamp / lerp / seg / eio / spring / mulberry / monotone / track / env`）已内置在 `references/lemo-styles/lib.js`。

---

## 二、Canvas 2D × HyperFrames 原生 `hf-seek` 桥接模板（核心技术）

`lemo-opuscar` 的画布合约是 `render(t)`，与 HyperFrames 原生 Canvas `hf-seek` 协议 **100% 天然兼容**。搭建工程时，无需使用 `lemo-opuscar` 的 `build.sh` / `mux.sh`，直接按以下标准架构写进 HyperFrames 项目即可（硬件 GPU 秒级渲染）：

```html
<!-- index.html（以 16:9 1920×1080 或 9:16 1080×1920 为例） -->
<div id="root" data-composition-id="main" data-start="0" data-duration="<总时长>" data-width="1920" data-height="1080">
  <!-- 1. 全代码手绘 Canvas 2D 主舞台 -->
  <div id="stage" class="clip" data-composition-id="stage" data-composition-src="compositions/stage.html"
       data-track-kind="graphics" data-track-index="1" data-start="0" data-duration="<总时长>"
       data-width="1920" data-height="1080" style="position:absolute;inset:0;z-index:10;"></div>

  <!-- 2. 胖虎确定性大字字幕层（独立于画布运镜，始终清晰稳固） -->
  <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html"
       data-track-kind="captions" data-track-index="2" data-start="0" data-duration="<总时长>"
       data-width="1920" data-height="1080" style="position:absolute;inset:0;z-index:50;"></div>

  <!-- 3. 豆包小何配音 + 温暖 BGM -->
  <audio id="vo-seg1" class="clip" src="assets/audio/seg1.mp3" data-start="0" data-duration="..." data-volume="1" data-track-index="3"></audio>
  <audio id="bgm-main" class="clip" src="assets/bgm/03-inspired.mp3" data-start="0" data-duration="<总时长>"
         data-volume="0.13" data-fade-in="0.3" data-fade-out="0.6" data-track-index="4"></audio>
</div>
```

在 `compositions/stage.html`（`<template>` 内）接入 `hf-seek`：

```html
<canvas id="c" width="1920" height="1080" style="position:absolute;inset:0;width:100%;height:100%;display:block;"></canvas>
<script>
  // 1. 引入/内联 references/lemo-styles/lib.js 的确定性工具（禁用裸 Math.random / Date.now / requestAnimationFrame）
  // 2. 按所选风格的 engine-ref（PEN/BLOB、joints/simulate、inkDraw/markerDraw、Stroke/Ink）编写纯函数 render(t)
  function render(t) {
    // 任意时刻 t 的画面完全由 t 唯一决定，支持任意跳帧与并发渲染
  }
  window.addEventListener("hf-seek", (e) => { render(e.detail.time); });
  render(0);
  // 注册空 paused timeline（避免 HyperFrames 等待超时）
  window.__timelines = window.__timelines || {};
  window.__timelines["stage"] = gsap.timeline({ paused: true });
</script>
```

---

## 三、横屏 `16:9` vs 竖屏 `9:16` 排版与手机可读性铁律

无论用户选择横屏还是竖屏，**画布内标注文字 + 底部字幕**都必须严格遵循手机可读性红线：

| 参数 | 横屏 `16:9`（`1920×1080` · B站/油管/视频号横屏） | 竖屏 `9:16`（`1080×1920` · 抖音/视频号/小红书） |
|---|---|---|
| **有效绘图安全区** | `x: 110–1810`, `y: 80–890`（底部留 `190px` 给字幕） | `x: 84–932`（右避让 `148px`）, `y: 210–1360`（底避让 `420px`） |
| **画布内手绘中文标注** | **≥ `36px`**（标题 `64–96px`，核心大数字 `96–148px`） | **≥ `34px`**（标题 `56–76px`，核心大数字 `96–140px`），严禁 `<28px` 蚂蚁字 |
| **底部独立字幕层** | `y: 940–1020`，`44–48px` 粗体高对比（可加极简暖纸条底纹或纸底粗描边），单行 `≤18` 字 | `y: 1390–1500`（距底 `≥420px`），`44–48px` 无框粗体加纸底描边，单行 `≤14` 字 |
| **帧率与抖动原则** | `30fps`（`sketchnote` / `marker-paper` 线稿按 `12fps` 确定性步进 boil，镜头移动保持平滑 `30fps`；`ipad-sketch` 绝不抖动） | 同左；镜头缩放时线宽随世界坐标同步，避免细线发虚 |

---

## 四、胖虎本土化与避坑铁律

1. **严格复用胖虎配音与合规底座**：
   - 不使用 `lemo-opuscar` 默认的英文 Kokoro / Edge-TTS，**统一走 `qc_panghu.py`（0 红）+ `vo_panghu.py`（豆包 2.0 小何女声）**；
   - 画面动作、画笔落线、脉冲触发、撕纸转场时间点，**全部锚定豆包小何 `words[].start` 字级时间戳**；
   - 结尾同样以 `这里是胖虎的花房，下期见。` 干脆收口（说完 `0.5s` 结束）。
2. **中文字体与笔画简化务实原则**：
   - 英文 `lemo-opuscar` 示例用 `glyphs.json` 对拉丁字母做骨架拆笔，中文汉字笔画极多不必强跑 `skeleton.py`；
   - 中文标注与标题统一用 `@font-face` 声明本机 `Songti SC` / `PingFang SC` / 手写感字体，并通过 `clip-path` 或 Canvas 铅笔纹理蒙版逐字/逐词刷出，**既保 100% 锐利零错字，又极大节省制作耗时**。
3. **控制单页复杂度（防止做太久）**：
   - 45–60 秒短视频：每页/每屏聚焦 **1 个核心隐喻或算式**（`ipad-sketch` / `sketchnote` 全片 `4–6` 个主图块；`marker-paper` 全片 `3–5` 张撕纸页；`stick-explainer` 全片 `3–4` 组火柴人调度），兼顾高级质感与高效出片。
