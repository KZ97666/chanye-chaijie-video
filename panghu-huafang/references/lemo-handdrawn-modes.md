# 胖虎的花房 · 8 套全代码电影级视觉引擎规范（Lemo-Opuscar × HyperFrames 融合版）

> **2026-12-03 首期纳入 4 套手绘引擎；2026-12-06 扩充 4 套「趣味爆款财经」引擎**
> 本规范将 `lemomo-ai/lemo-opuscar` 中最契合「胖虎的花房」的 **8 套纯代码 Canvas 2D 物理级视觉引擎**（4 套暖系手绘 + 4 套趣味爆款财经）直接嫁接到现有的 **HyperFrames + 豆包小何女声 + `qc_panghu.py`** 自动化底座上：
> - **零额外视频/生图成本（¥0）**、**纯 Canvas 2D 零 WebGL 崩盘风险**、**零外部依赖膨胀**；
> - **横屏 `16:9`（`1920×1080`）与竖屏 `9:16`（`1080×1920`）双画幅通吃**；
> - **100% 隔离主号「半只肥猫」**：拒绝黑金顶栏、网格蓝图、赛博暗黑研报风，用**有趣、生动、有故事感**的视觉语言把财经讲成脱口秀、游戏与微缩剧场。

---

## 一、8 套全代码视觉引擎选型对照表

每套风格的完整原版规范（`STYLE.md`）、参考海报（`poster.jpg`）与可复用 Canvas 2D 引擎源码均已内置在 `references/lemo-styles/` 下，创作前**必须先读对应目录的 `STYLE.md` 与引擎源码**：

### A 组 · 4 套「趣味爆款财经」引擎（高完播 / 强记忆点 / 把财经讲好玩）

| 风格代号 | 中文名 | 内置参考目录 | 核心材质与拿手绝活 | 最适配的胖虎爆款财经选题 |
|---|---|---|---|---|
| **`comic-history`** | **纸偶搞笑漫画** | `references/lemo-styles/comic-history/`（`STYLE.md` + `engine-ref.html` + `poster.jpg`） | 暖纸复古底图 + **黄铜两脚钉拼接纸偶** + 夸张换头表情包 + 漫画分格/吐槽气泡（红字大喊）+ **剪纸/贴纸/撕地盘/盖章**物理动作 | **商战脱口秀天花板**：巨头抢市场、商业史瓜、品牌恩怨、份额争夺、政策/规则博弈 |
| **`rubber-hose`** | **橡皮管魔性动画** | `references/lemo-styles/rubber-hose/`（`STYLE.md` + `toon.js` + `chars.js` + `bg.js` + `ui.js` + `film.js` + `poster.jpg`） | 1930s 黑白胶片手绘感 + **万物皆有脸和橡皮管手脚** + 白手套/派眼 + **全屏跟着节拍弹性呼吸摇摆** + 夸张伸缩变形 | **吐槽热搜/消费陷阱神技**：9.9 咖啡/奶茶成本战、消费套路、打工人钱包保卫战、市场狂热反讽 |
| **`pixel-rpg`** | **16位像素 RPG** | `references/lemo-styles/pixel-rpg/`（`STYLE.md` + `px.js` + `sprites.js` + `portraits.js` + `ui.js` + `font.js` + `scenes.js` + `poster.jpg`） | 纯正 16-bit 像素点阵（整数倍最近邻清晰放大）+ **RPG 角色精灵/32×32 头像对话框/HP血条/金币掉落/升级特效/回合对战** | **打怪式财经通关**：赚钱逻辑、护城河对决、普通人理财避坑、商业模式升级打怪 |
| **`isometric-picture-book`** | **等距绘本微缩剧场** | `references/lemo-styles/isometric-picture-book/`（`STYLE.md` + `engine.js` + `kit.js` + `film.js` + `places.js` + `poster.jpg`） | 暖纸等距 30° 三色调平涂 + **屋顶/外壳像纸片一样掀开** + 成群小人按规则排队移动 + **思源宋体大字直接印在地面逐字落地** | **单店/产业链赚钱拆解神技**：一家奶茶店/超市怎么赚钱、翻台率/坪效、供应链瓶颈、排队经济学 |

### B 组 · 4 套「暖系手绘板书」引擎（温润治愈 / 算账推演 / 一图流干货）

| 风格代号 | 中文名 | 内置参考目录 | 核心材质与拿手绝活 | 最适配的胖虎选题 |
|---|---|---|---|---|
| **`ipad-sketch`** | **平板速写讲解** | `references/lemo-styles/ipad-sketch/`（`STYLE.md` + `engine-ref.html`） | 奶油纸底 `#F3EADB` + 颗粒感铅笔线 `#43362E` + **错位套印粉彩色块（Risograph 错版感）** + 干净触控笔跟随绘制 + 双指推拉/旋转整张画布；**先描线后逐笔涂色，绝不画面抖动** | **胖虎旗舰画报风**：消费品拆解（咖啡/奶茶/零食/日用品）、商业故事、16:9 置顶代表作 |
| **`stick-explainer`** | **物理火柴人讲解** | `references/lemo-styles/stick-explainer/`（`STYLE.md` + `full.js` + `engine-ref.html`） | 暖白纸 `#F3F0EA` + 墨线 `#24242C` + **唯一橘红强调色 `#EB4A2A`**；弹簧物理骨骼驱动的连续曲线火柴人，**牵手连成一根曲线、红脉冲沿人链传导、圆环/地球十倍拉远** | **逻辑与传导链天花板**：产业链传导、挤兑/羊群效应、复利倍增、供需链条、人脉网络 |
| **`sketchnote`** | **速写笔记海报** | `references/lemo-styles/sketchnote/`（`STYLE.md` + `engine-ref.html`） | 点阵暖白纸 `#FBFAF6` + **12fps 轻微抖动针管笔** + 灰/黄两支半透明马克笔 `multiply` 叠色 + 镜头跟着笔尖画完一整页，**结尾拉远变成一张完整知识海报** | **全景一图流干货**：行业商业模式全景、三步看懂某门道（结尾帧可直接截作公众号/小红书配图） |
| **`marker-paper`** | **三色马克笔撕纸** | `references/lemo-styles/marker-paper/`（`STYLE.md` + `pen.js` + `film.js`） | 哑光白纸 `#FAF9F5` + 圆头粗马克笔 **黑（结构）/ 蓝（已知）/ 红（结论答案）**，真实墨水重叠加深，一页算完直接 **撕纸翻下一页（Peel 转场）** | **纯算账 / 反常识推导**：成本拆解、账单推演、破除消费误区、一题一页爽感算账 |

> 公共数学与确定性随机工具（`clamp / lerp / seg / eio / spring / mulberry / monotone / track / env`）已内置在 `references/lemo-styles/lib.js`。

---

## 二、Canvas 2D × HyperFrames 原生 `hf-seek` 模块化桥接模板（核心技术 · 防断流版）

`lemo-opuscar` 的画布合约是 `render(t)`，与 HyperFrames 原生 Canvas `hf-seek` 协议 **100% 天然兼容**。

> **⚠️ 模块化小文件硬铁律（2026-12-08 定案，彻底根治长代码输出断流）**：
> - **严禁**再把整支 60–80 秒视频的全部 4 拍动画硬塞进单个 `700–1100` 行的 `compositions/stage.html`（单次输出过长极易触发流式连接断流并反复重试卡死，也会触发 HyperFrames `composition_file_too_large` 警告）。
> - **必须拆成「公共引擎 + 4 拍独立 JS 模块 + 极薄 `stage.html` 调度壳」**：
>   - `assets/engine.js`（**≤250 行**）：确定性工具（`clamp / lerp / seg / spring / mulberry`）、暖纸纹理预烘焙、本风格核心绘制原语（纸偶/等距/橡皮管/画笔），全部挂到 `window.PANGHU`。
>   - `assets/act1.js` ~ `assets/act4.js`（**每个 ≤240 行，每轮最多写 1–2 个文件**）：分别注册 `window.PANGHU.drawAct1(g, t)` ~ `drawAct4(g, t)`，共享同一块 Canvas 2D 世界坐标，既保证小文件秒级落盘，又 100% 保留跨拍连续运镜与撕纸过渡。
>   - `compositions/stage.html`（**≤60 行**）：极薄调度壳，只放 `<canvas id="c" data-layout-allow-overflow>` 和 `hf-seek` 事件分发。

搭建工程时，无需使用 `lemo-opuscar` 的 `build.sh` / `mux.sh`，直接按以下模块化标准架构写进 HyperFrames 项目即可（硬件 GPU 秒级渲染）：

```html
<!-- index.html（以 9:16 1080×1920 或 16:9 1920×1080 为例） -->
<head>
  <meta charset="UTF-8">
  <script src="assets/gsap.min.js"></script>
  <!-- 按顺序加载模块化纯函数引擎与 4 拍场景（HyperFrames 自动打包并共享到 window.PANGHU） -->
  <script src="assets/engine.js"></script>
  <script src="assets/act1.js"></script>
  <script src="assets/act2.js"></script>
  <script src="assets/act3.js"></script>
  <script src="assets/act4.js"></script>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="<总时长>" data-width="1080" data-height="1920">
  <!-- 1. 全代码手绘 Canvas 2D 主舞台（极薄调度壳 ≤60 行） -->
  <div id="stage" class="clip" data-composition-id="stage" data-composition-src="compositions/stage.html"
       data-track-kind="graphics" data-track-index="1" data-start="0" data-duration="<总时长>"
       data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:10;"></div>

  <!-- 2. 胖虎确定性大字字幕层（独立于画布运镜，始终清晰稳固） -->
  <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html"
       data-track-kind="captions" data-track-index="2" data-start="0" data-duration="<总时长>"
       data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:50;"></div>

  <!-- 3. 第 0 帧内置封面（0.00–0.60s，含主体公司名） -->
  <div id="cover" class="clip" data-composition-id="cover" data-composition-src="compositions/cover.html"
       data-track-kind="graphics" data-track-index="3" data-start="0" data-duration="0.60"
       data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:90;"></div>

  <!-- 4. 豆包小何配音 + 温暖 BGM + 拟音 -->
  <audio id="vo-seg1" class="clip" src="assets/audio/seg1.mp3" data-start="0.60" data-duration="..." data-volume="1" data-track-index="4"></audio>
  <audio id="bgm-main" class="clip" src="assets/bgm/03-inspired.mp3" data-start="0" data-duration="<总时长>"
         data-volume="0.13" data-fade-in="0.3" data-fade-out="0.6" data-track-index="5"></audio>
</div>
</body>
```

在 `compositions/stage.html`（`<template>` 内，保持 **≤60 行**）接入 `hf-seek`：

```html
<template>
  <style>
    @font-face { font-family: "PanghuSerif"; src: local("Songti SC"), local("STSong"), local("PingFang SC"); font-weight: 100 900; }
    @font-face { font-family: "PanghuSans";  src: local("PingFang SC"), local("Heiti SC"), local("STHeiti");  font-weight: 100 900; }
    #root { position: absolute; inset: 0; overflow: hidden; background: #F1E8D2; }
    canvas#c { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
  </style>
  <div id="root" data-composition-id="stage" data-width="1080" data-height="1920">
    <canvas id="c" width="1080" height="1920" data-layout-allow-overflow></canvas>
  </div>
  <script>
    (function () {
      const c = document.getElementById("c");
      const g = c.getContext("2d");
      const P = window.PANGHU;
      function render(t) {
        P.renderFrame(g, t); // 内部按 t 分发到 P.drawAct1 ~ P.drawAct4（纯函数、零随机）
      }
      window.addEventListener("hf-seek", (e) => { render(e.detail.time); });
      render(0);
      window.__timelines = window.__timelines || {};
      window.__timelines["stage"] = gsap.timeline({ paused: true });
    })();
  </script>
</template>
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
   - 45–60 秒短视频：每页/每屏聚焦 **1 个核心隐喻或算式**（`ipad-sketch` / `sketchnote` 全片 `4–6` 个主图块；`marker-paper` 全片 `3–5` 张撕纸页；`stick-explainer` 全片 `3–4` 组火柴人调度；`comic-history` 全片 `4–5` 格漫画分镜 + 2 个主纸偶；`rubber-hose` 全片 `3–4` 个魔性拟人道具场景；`pixel-rpg` 全片 `3–4` 个 RPG 关卡/对战/结算场景；`isometric-picture-book` 聚焦 **1 个核心实景场所** 掀顶拆解），兼顾电影级趣味质感与 5–10 分钟高效出片。
4. **4 套趣味财经引擎本土化避坑提示**：
   - **`comic-history`**：商业主题中用**纸偶角色代表品牌/阵营/产品形态**（严禁画真实人物肖像，严禁涉及地缘对抗）；竖屏 `9:16` 采用纵排漫画分格，气泡短词控制在 `2–6` 字，红色粗体醒目；
   - **`rubber-hose`**：竖屏 `9:16` 取消 16:9 两侧黑边，保留复古圆角胶片框 + 强烈黑白对比；把商品/账单/咖啡杯/钱包直接变成带白手套和笑脸的拟人主角；
   - **`pixel-rpg`**：像素主舞台用整数倍最近邻放大（`imageSmoothingEnabled = false`）保证像素锐利；**中文大字幕与核心数字用高清确定性像素/粗体独立层覆盖**，避免在 320px 低分辨率像素画布里硬画复杂汉字导致发糊；
   - **`isometric-picture-book`**：地面思源宋体大字只放 **3–6 字核心关键词或核心数字**，确保不被前景小人或高墙遮挡，手机竖屏视角下放大等距比例让小人与店面清晰可辨。
