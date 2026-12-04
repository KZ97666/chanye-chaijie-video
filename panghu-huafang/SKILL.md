---
name: 胖虎的花房视频
description: 独立于「半只肥猫 / 产业拆解视频」的全新账号手绘视频生产管线，专供「胖虎的花房」使用。横屏 16:9 / 竖屏 9:16 通吃，内置 5 套零视频费手绘视觉引擎（默认日更主力：9:16 现代 Q 版蜡笔手绘 + 小胖虎 IP + HyperFrames 2.5D 纸片定格动效；内置 4 套 Lemo-Opuscar 全代码电影级手绘引擎：ipad-sketch 平板速写、stick-explainer 物理火柴人、sketchnote 速写海报、marker-paper 三色马克笔撕纸，通过 HyperFrames hf-seek 无缝渲染；并保留 3:4 白板与手账画报备选）+ 豆包 Seed-TTS 2.0 真人口语女声小何（zh_female_xiaohe_uranus_bigtts）+ 4 拍聊天体商业叙事 + 干脆收口（「这里是胖虎的花房，下期见。」）+ 严守合规与防串台校验。触发词：胖虎的花房、用胖虎做、胖虎视频、胖虎风格、平板速写、火柴人讲解、速写笔记、马克笔撕纸。
---

# 胖虎的花房 · 多风格手绘短视频生产管线

本技能专为独立账号 **「胖虎的花房」** 打造，在**视觉骨架、暖纸材质、字体体系、女声声纹、BGM、叙事结构、口播词库与固定署名** 8 个维度上与「半只肥猫 / 产业拆解视频」**100% 彻底隔离**，确保同平台双号零同质化、零关联感。

---

## 一、固定锁定参数（与半只肥猫完全隔离）

| 项 | 胖虎的花房锁定值 | 隔离与适配说明 |
|---|---|---|
| **支持画幅** | **默认竖屏 `9:16`（`1080×1920`, 30fps）**；**同步支持横屏 `16:9`（`1920×1080`, 30fps）**（深度代表作/B站/视频号横屏）；`3:4` 保留给历史备选 | 横竖版均自由适配；`9:16` 严守右避让 `148px`、底避让 `400px`；`16:9` 严守底留 `190px` 字幕安全区 |
| **配音引擎** | 豆包 Seed-TTS 2.0 (`scripts/vo_panghu.py`) | 凭证读 `~/.config/vo/doubao.env` |
| **锁定女声** | **`zh_female_xiaohe_uranus_bigtts`**（小何 2.0 · 真人口语女声） | `speech_rate=3`（黄金 ~275 字/分自然聊天语速，真人感强、不赶场不拖沓）；快节奏备选：`zh_female_shuangkuaisisi_uranus_bigtts` |
| **BGM 与音效** | `03-inspired.mp3`（温暖明快商业质感） | 严禁复用 `01-tech-live.mp3`；人声下压 `data-volume="0.13"` |
| **手绘视觉武器库** | **5 套零视频费主力手绘引擎（见第二节智能路由表）** + 2 套保留备选（`3:4` 逐笔白板 `whiteboard-comic-mode.md` / 轻奢手账 `visual-and-bookends.md`） | 全系暖白/奶油纸底 + 温润手绘质感，严禁出现黑金顶栏、网格蓝图、赛博暗黑流与等宽代码字 |
| **专属字体** | 标题/关键词：`Songti SC / STSong`（衬线宋体）或手写感字；正文/字幕：`PingFang SC` | 严禁使用等宽代码字（SF Mono / JetBrains Mono） |
| **专属署名** | **`这里是胖虎的花房，下期见。`** | 干脆利落收口（说完 0.5s 结束，严禁文艺拖沓）；严禁出现任何「半只肥猫」「不声不响的卡点」「排雷三问」等串台词 |
| **手机端字号铁律** | **最小 `≥28px` / 字幕 `44–48px` / 巨数 `≤160px`** | **全局硬红线（详见 `references/mobile-readability.md`）**：全片禁止 `<28px` 蚂蚁字，单行字幕 `9:16 ≤14 字` / `16:9 ≤18 字`（语义断句、零词中断行），所有文字与数字由确定性图层渲染，确保 `text_below_floor = 0` |

---

## 二、5 套主力手绘引擎智能路由（按题材自动匹配，或由用户点名切换）

| 风格代号 | 定位与推荐画幅 | 规范与内置引擎 | 核心视觉特点 | 最适合的选题 |
|---|---|---|---|---|
| **`q-doodle`（默认日更主力）** | 高频日更 · 萌趣有 IP（默认 `9:16`，约 5–8 分钟出片） | `references/q-doodle-9x16-mode.md` | `#F8F6EF` 暖白纸 + 粗黑蜡笔线 + 黄/蓝/红三色 + 内置 `image-generator` 批生无字静帧（可含 Q 版小胖虎橘猫出镜）+ HyperFrames 2.5D 纸片定格动效；附可选 Flow 替换包 | 日常商业洞察、消费故事、45–60s 高频短视频 |
| **`ipad-sketch`（平板速写）** | 旗舰画报级 · 消费拆解（推荐 `16:9` 或 `9:16`） | `references/lemo-handdrawn-modes.md` + `lemo-styles/ipad-sketch/` | 奶油纸 `#F3EADB` + 颗粒感铅笔线 + Risograph 错位粉彩色块 + 触控笔逐笔绘制 + 双指缩放旋转画布 | 消费品拆解、商业故事、置顶深度代表作 |
| **`stick-explainer`（物理火柴人）** | 逻辑传导链天花板（推荐 `16:9` 或 `9:16`） | `references/lemo-handdrawn-modes.md` + `lemo-styles/stick-explainer/` | 暖白纸 `#F3F0EA` + 弹簧骨骼流畅曲线火柴人 + 连续牵手曲线 + 唯一橘红 `#EB4A2A` 脉冲传导 + 缩放拉远 | 产业链传导、挤兑/羊群效应、复利倍增、供需关系 |
| **`marker-paper`（三色马克笔撕纸）** | 算账破局 / 反常识推导（推荐 `16:9` 或 `9:16`） | `references/lemo-handdrawn-modes.md` + `lemo-styles/marker-paper/` | 哑光白纸 `#FAF9F5` + 黑（结构）/ 蓝（已知）/ 红（结论）圆头粗马克笔真实墨水叠深 + 一页算完撕纸翻页 | 算成本账、财务拆解、破除消费误区、公式推演 |
| **`sketchnote`（速写海报）** | 全景一图流干货（推荐 `16:9` 或 `9:16`） | `references/lemo-handdrawn-modes.md` + `lemo-styles/sketchnote/` | 点阵纸 `#FBFAF6` + 12fps 微抖针管笔 + 灰/黄半透明马克笔叠色 + 镜头跟笔书写，结尾拉远成一张完整知识海报 | 行业全景、三步看懂某模式、可同步截长图发图文 |

- **默认路由规则**：用户未指定风格时，默认用 **`q-doodle`（9:16）**；若选题明显偏「传导链/挤兑/复利」「硬核算账」「一图流全景」或用户要横屏深度精品，可在关 3A 主动建议切对应 `lemo-opuscar` 手绘引擎；用户明确点名「白板风 / 手账风」时随时切回 `references/whiteboard-comic-mode.md` / `references/visual-and-bookends.md`。

---

## 三、4 拍聊天体叙事结构（彻底告别五段理工八股）

胖虎的花房不从枯燥工程参数切入，而是像**在花房喝茶聊天一样，从日常体感/热搜现象出发，温柔又透彻地剥开商业与产业真相**：

1. **`【1 聊现象】`（约 15–20%）**：从普通人刷到的热搜、日常消费体感或反常识商业现象切入，温柔抛出一句好懂的反问。
2. **`【2 剥洋葱】`（约 25–30%）**：用生活化、有画面感的视觉隐喻，剥开表面热闹背后的真实商业/物理门道，顺手划清事实边界。
3. **`【3 看门道】`（约 30–35%）**：用清晰可复算数字 + 直观对比摆出最关键的事实（主语落在产品/环节/商业模式，绝不写成股票清单；精确数字与关键词由确定性图层呈现）。
4. **`【4 留余味】`（约 15–20%）**：一句大白话干脆点题（绝不文艺拖沓）+ 专属利落收口：`这里是胖虎的花房，下期见。`（说完 0.5 秒干净结束）。

---

## 四、标准执行流程

### 关 1 · 聊天体文案改写 + `qc_panghu.py` 合规与防串台质检
- 严守全部 L1 合规红线：同一条视频点名上市公司 **≤ 2 家**、盈利/估值口径 **≤ 1 次（目标 0 次）**、零证券指向词、零预测句式、零站外导流、零承诺性表述、零涉外对抗词。
- 严守**防串台红线**：禁用“半只肥猫、卡点、硬账、排雷三问、不声不响”等 A 号标志词。
- 运行专属质检脚本：
  ```bash
  python3 ~/.gemini/config/skills/胖虎的花房视频/scripts/qc_panghu.py <script.md>
  ```
  必须 **0 红** 放行。

### 关 2 · 豆包 2.0 女声配音 + 字级时间戳
- 拆为 `assets/audio/seg1.txt` ~ `seg4.txt`（英文缩写加空格防误读），逐段调用：
  ```bash
  python3 ~/.gemini/config/skills/胖虎的花房视频/scripts/vo_panghu.py assets/audio/seg1.txt -o assets/audio/seg1.mp3 --json assets/audio/seg1.json
  ```

### 关 3 · 分镜编排 + 场景搭建（HyperFrames 统一渲染底座）

1. **关 3A · 输出《分镜视觉编排表》（先锁风格、画幅、隐喻与卡点，再动手）**：
   - 依据 `words[].start` 字级时间戳写出 `<project>/storyboard.md`，明确所选引擎（`q-doodle` / `ipad-sketch` / `stick-explainer` / `marker-paper` / `sketchnote` / 备选）与画幅（`9:16` 或 `16:9`）；
   - **自查 4 条红线**：① 100% 隔离校验（零黑金顶栏、零 5 节进度条、零等宽代码字、零串台词）；② 关键词、数字与笔触落点精确对齐 `words[].start`；③ 文字与主体严格落在对应画幅安全区；④ 严格遵守 HyperFrames 确定性合约（禁用 `Math.random()` / `Date.now()` / `repeat: -1` / `requestAnimationFrame`）。
   - 默认向用户展示精简版分镜表确认后再制作；用户要求「直接出片 / 试跑样片」时自查完立即进入关 3B。

2. **关 3B · 按所选引擎搭建 HyperFrames 工程**：
   - **路线 A · `q-doodle`（默认日更主力，见 `references/q-doodle-9x16-mode.md`）**：
     - 顺序调用内置 `image-generator` 批生无字 Q 版蜡笔手绘静帧（避开并发 503）至 `assets/stills/shot01.jpg` ...，同步生成 `blank-paper.png` 和可选 `<project>/flow-upgrade-prompts.md`；
     - 搭 HyperFrames 工程：`#F8F6EF` 暖白底 + `multiply` 无缝融合静帧（存在 `assets/clips/shotXX.mp4` 时自动优先加载）+ 5 套 2.5D 纸片定格动效 + 确定性大字关键词/算账数字/安全区字幕 + `03-inspired.mp3`。
   - **路线 B · 4 套全代码电影级手绘引擎（`ipad-sketch` / `stick-explainer` / `sketchnote` / `marker-paper`，见 `references/lemo-handdrawn-modes.md`）**：
     - 先读取对应 `references/lemo-styles/<风格>/STYLE.md` 与内置引擎参考源码（及 `lemo-styles/lib.js`）；
     - 搭 HyperFrames 工程（`1920×1080` 或 `1080×1920`）：主画布 `compositions/stage.html` 通过 Canvas 2D + `window.addEventListener("hf-seek", (e) => render(e.detail.time))` 逐帧驱动原汁原味的手绘物理笔触与运镜 + 独立确定性中文大字幕层 `compositions/captions.html` + 豆包小何配音与 `03-inspired.mp3`。
   - **路线 C · 保留备选**：用户点名「3:4 白板 / 手账」时按 `whiteboard-comic-mode.md` / `visual-and-bookends.md` 执行。

### 关 4 · 静态 Check + 关键帧手机端视觉验收
- 运行 `hyperframes check --json` 确保 `lint.errorCount === 0` 且 **`text_below_floor`（28px 手机最小字号底线）为 0 命中**。
- 运行 `hyperframes snapshot` 抽帧核验，按手机视角确认画面清晰、暖纸底连贯无闪烁、字幕与平台 UI 零遮挡、与「半只肥猫」零视觉关联。

### 关 5 · 渲染 30fps MP4 + 终片动态自检 + 响度校验 + 随片交付发布标题
- 顺序渲染 30fps MP4（**一次只渲一条**，避免内存吃紧）。
- **终片 MP4 原生动态自检**：直接调用 `read_file` 完整审看输出 `.mp4` 成片，核查：① 动态丝滑无闪烁无乱码；② 关键词/笔触/脉冲精准卡在小何女声字级出口，字幕严丝合缝；③ 画面 100% 温暖干净无串台；④ 说完 `这里是胖虎的花房，下期见。` 后 `0.5s` 内干脆收尾。
- 用 `ffmpeg loudnorm` 实测综合响度落在 `-14.5 ~ -16.5 LUFS`、真峰值 `≤ -1.0 dBTP` 后交付。
- **强制交付要求**：每次交付视频时，**必须随片一并给出可直接复制发布的标题（1 个主推标题 + 2 个备选标题 + 简短正文导语与话题标签）**，坚持朴素口语、严格遵守合规红线。
