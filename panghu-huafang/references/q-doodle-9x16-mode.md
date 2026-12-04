# 胖虎的花房 · 主力模式：9:16 现代 Q 版蜡笔手绘动画规范

> **2026-12-03 用户定案（当前主力默认模式）**
> 本模式融合开源项目 `kaomei/hand-drawn-video-prompts` 的现代 Q 版手绘蜡笔美学与「胖虎的花房」全自动合片底座：
> - **默认全自动省钱出片（¥0 视频生成费）**：内置 `image-generator` 批量生成 9:16 Q 版蜡笔手绘无字静帧 → **HyperFrames 2.5D 纸片定格动效引擎**演活画面 + 精确叠加手写感关键词/核心数字/9:16 安全区大字幕 + 豆包小何配音与响度验收，全程免进剪映；
> - **零阻力 Flow 可选升级**：每次自动顺手产出 `<project>/flow-upgrade-prompts.md`，若某条爆款想用谷歌会员积分在 Flow 里给前 2–3 个黄金镜头做真 AI 图生视频，把生成的无声 MP4 丢进 `assets/clips/` 重渲即可无缝替换。
> - **隔离保障**：沿用暖白纸 `#F8F6EF` + 粗黑蜡笔线 + 向日葵黄/钴蓝/番茄红，与主号「半只肥猫」100% 彻底隔离；原 `3:4`「真·逐笔手绘白板（`whiteboard-comic-mode.md`）」与「轻奢手账画报风（`visual-and-bookends.md`）」全部保留，随时可切回。

---

## 一、固定视觉基线（杜绝批次画风漂移）

| 视觉元素 | 锁定规范 | 核心意图 |
|---|---|---|
| **画幅与帧率** | **`9:16` 竖屏（`1080 × 1920`, `30fps`）** | 抖音 / 视频号 / 小红书竖屏原生满屏冲击力 |
| **统一纸底色** | **固定纯色 `#F8F6EF`**（极轻微低对比纸张颗粒） | 杜绝暗角、泛黄脏渐变、灰褐底与切镜底色闪烁 |
| **线条质感** | **粗黑不规则手绘蜡笔/马克笔轮廓**（`#1B252D`） | 温润手作漫画感，自然亲和、非冰冷矢量框图 |
| **核心三原色** | **向日葵黄 `#FFE033`** + **饱和钴蓝 `#0058A3`** + **番茄红 `#D93829`**（仅允许极少量柔和灰绿点缀） | 高对比克制配色，手机小屏 0.3 秒抓眼 |
| **人物与构图** | **自然克制 Q 版比例**（头略大、身略小，严禁巨头小身/凸眼/写实 AI 脸）；每镜 `1–2` 主角 + `2–4` 大视觉组，主体占画面宽度 `60%–70%` | 人物靠发型/眼镜/服装/道具建立辨识度，物件可适度夸张承载笑点与隐喻 |
| **文字生成红线** | **静帧一律生成「纯画面无文字安全版」**（`No readable text, letters, numerals, logos`） | 100% 杜绝 AI 写错汉字或畸变数字；所有中文关键词、关键数据、公司名、口播字幕全部由 HyperFrames 确定性图层渲染 |

### 每条生图 Prompt 必须自包含的核心视觉签名

调用 `image-generator`（或输出 Flow 生图提示词）时，**每条镜头 Prompt 必须完整包含以下视觉约束，严禁写“同上”**：

```text
modern Q-version hand-drawn crayon illustration, vertical 9:16 aspect ratio, flat uniform warm-white sketchbook paper background with exact base color #F8F6EF and only extremely subtle low-contrast paper grain, thick imperfect black hand-drawn marker/crayon outlines, bold flat wax-crayon color blocks in sunflower yellow, saturated cobalt blue and vivid tomato red with at most a tiny muted-green accent, natural restrained Q-version character proportions (no oversized bobblehead, no bulging eyes, no photorealistic face), 2 to 4 large readable visual groups occupying the central 60%–70% width and middle-upper frame (leaving clean generous warm-white negative space at top 18%, right edge, and bottom 28% for mobile UI and subtitles). No readable text, no Chinese or English letters, no numerals, no logos, no watermark, no sticky notes, no speech bubbles, no border frame, no vignette, no gradient background, no glossy 3D, no photorealism, no cyber HUD, no dark background.
```

---

## 二、9:16 手机端绝对安全区布局（1080 × 1920）

严格遵循 `references/mobile-readability.md` 与全局手机端铁律：

| 区域 | 像素坐标（`1080×1920`） | 承载内容 | 硬红线 |
|---|---|---|---|
| **顶部避让区** | `y: 0–190` | 纯净 `#F8F6EF` 暖白纸留白 | 避开状态栏/搜索栏，不放核心文字 |
| **顶部手绘关键词 / 节拍眉标区** | `y: 200–340`（左 `84px` 起，右留 `≥148px`） | HyperFrames 确定性渲染的 **2–6 字手绘风短关键词** 或 **核心大数字**（`52–120px`） | **直接落在纸面留白处**（可配手绘荧光黄下划线或红圈），禁止使用笨重白色卡片框/便签框 |
| **核心 Q 版手绘插画主舞台** | `y: 340–1360`（居中偏上，右避让 `148px`） | AI 生成的 9:16 Q 版蜡笔插画主体 + 2.5D 纸片动效 | 严禁插画主体下沉压到字幕区 |
| **底部无框电影大字幕区** | `y: 1390–1500`（距底 `≥420px`） | 无框高对比大字幕：`44–48px`、`font-weight: 900`、`#1B252D` + `6px` `#F8F6EF` 四向描边 | 单行严格 `≤14` 字、语义断句、**零词中断行**，关键词可用 `#D93829` 番茄红或 `#0058A3` 钴蓝高亮 |
| **底部平台 UI 绝对避让区** | `y: 1520–1920`（底 `400px`）+ 右侧 `x: 932–1080`（右 `148px`） | 纯净 `#F8F6EF` 暖白纸留白 | 完全避让抖音/视频号底部账号名、文案、进度条与右侧点赞/收藏/评论悬浮栏 |

---

## 三、4–6 秒语义分镜与视觉隐喻规则

1. **按真实语音边界切分，不按标点机械切**：
   - 先跑完豆包 2.0 小何女声（`vo_panghu.py`）拿到精确总时长与字级时间戳 `words[].start`；
   - 按观点转折、因果递进、比喻切换、反差揭晓拆分为 **每镜 4–6 秒**（45–60 秒短视频约 `8–12` 镜；2 分钟深度视频约 `18–24` 镜）；
   - **一镜只表达一个核心意思**，绝不把两三个概念硬塞进同一张画面。
2. **一秒读懂的视觉隐喻速查表**：
   | 口播关系 | 优先视觉隐喻（具体物件 + 位置关系） |
   |---|---|
   | **竞争 / 跑输** | 赛跑、追逐、拔河、独轮车爬坡 |
   | **成本 / 吞噬 / 烧钱** | 漏水水箱、重物压云、吞金大嘴机器、狂转电表 |
   | **验证 / 财报 / 算账** | 放大镜盯电表/账本、考试打红圈、天平称重、体检听诊 |
   | **选择 / 结论 / 反差** | 岔路口、切换开关、两扇门、把奖杯推到一旁 |
   | **风险 / 瓶颈 / 泡沫** | 墙体裂缝、摇晃积木塔、小警报灯、绷紧的绳索 |
3. **真实实体准确性守则**：
   - **知名人物**（如老黄、马斯克等）：使用合规的非写实 Q 版漫画化表现，靠公开身份锚点（银发黑皮衣+眼镜、火箭道具等）识别，严禁写实人脸克隆；
   - **胖虎专属出镜角色（可选增强 IP 记忆）**：可在开场/收尾或生活比喻镜头里，让一只圆润可爱的 **Q 版橘猫「胖虎」**（系一小块向日葵黄/钴蓝围巾或拿放大镜/小茶杯）客串观察者，强化账号统一 IP；
   - **公司名、精确金额、百分比、日期、国旗/Logo**：**严禁交给生图模型画字或乱画 Logo**，统一在 HyperFrames 确定性图层里以清晰大字/数字滚入/规范图标呈现。

---

## 四、零视频费全自动成片流水线（内置生图 + HyperFrames 2.5D 纸片定格动效）

### 阶段 A · 批量生成无文字 9:16 静帧（使用 `image-generator`）
- 按分镜表为每镜调用内置 `image-generator` 生成 `9:16` 竖版静帧，保存到 `<project>/assets/stills/shot01.png` ~ `shotNN.png`。
- **静帧速检 3 条**：① 无多余乱码假字/水印/边框；② 背景干净暖白、与主体分离清晰；③ 底部 25%–30% 留白干净、主体未贴边。若有单张构图跑偏或带乱码，**只重生那一张**。
- **无缝纸底融合技巧（消除镜头间微弱色差）**：
  - HyperFrames 画布底色锁定 `#F8F6EF`（可叠极轻点阵/纸纹）；
  - 将静帧图片以 `mix-blend-mode: multiply` 置于 `#F8F6EF` 画布上，并给图片施加轻微色阶提白（`filter: contrast(1.03) brightness(1.02)`）+ 上下柔边遮罩（`mask-image: linear-gradient(...)`），使不同静帧之间的暖白纸底 **100% 融为一体，切镜零闪烁、零接缝**！

### 阶段 B · 5 套 2.5D 纸片定格动效配方（把静帧“演活”，告别死板 PPT）

所有动效严格遵守 HyperFrames 合约：**仅用 GSAP `fromTo`、禁用 `Math.random()` / `Date.now()` / `repeat: -1`、严禁对 SVG `<rect>` 做 `scale`**。

| Card ID | 中文名 | 适用场景 | 2.5D 纸片动效实现核心 |
|---|---|---|---|
| **`paper-pop-reveal`** | 纸片定格弹入 | 每镜开场（`0.0–0.45s`） | 模拟空纸落画：`clip-path` 从中心/底部展开 + `scale: 0.94 → 1.00` + `y: 28 → 0`（`steps(6)` 或 `back.out(1.4)`），带着纸片贴上白板的清脆手作感 |
| **`doodle-cam-push`** | 手绘镜头呼吸推拉 | 常规 4–6 秒讲述段 | 驱动外层 `#shot-rig` 在镜头内做平滑单向推进或水平微摇（如 `scale: 1.00 → 1.07` 或 `x: 18 → -18`），配合 2–3 次 `±0.6°` 确定性定格微倾（`steps(1)` 模拟 `10fps` 纸片呼吸） |
| **`crayon-callout-stamp`** | 蜡笔红圈 / 重点划亮 | 关键词出口（精准对齐 `words[].start`） | 在顶部安全区（`y: 210–330`）用 `clip-path` 从左向右刷出马克笔黄 `#FFE033` 笔触底线 + 粗黑/番茄红大字关键词落纸（`56–72px`），或用纯 SVG `<path>` 在画面重点区手绘一个不规则番茄红圈（`strokeDashoffset` 0.35s 描完） |
| **`fact-number-badge`** | 算账大数字滚入 | 【3 看门道】关键数字/反差倍数 | 在顶部留白区以 `88–132px` 巨幅高对比数字（`tabular-nums` + 粗体宋体/圆润无衬线）垂直滚入并配简短单位注释（`≥32px`），让 Q 版插画负责故事隐喻、大数字负责硬核清晰 |
| **`comic-panel-switch`** | 撕纸 / 翻页轻切镜 | 镜头与镜头之间（`0.2s`） | 前一镜纸片轻弹微缩淡出，下一镜紧随口播语义切点弹出，搭配极轻柔纸张翻页/笔触音效（音量压低不盖人声） |

### 阶段 C · 收尾固定落版（`这里是胖虎的花房，下期见。`）
- 最后一个镜头说完 `这里是胖虎的花房，下期见。` 时，底部字幕干净收束，画面上方轻落「胖虎的花房」手绘风格暖红印章或 Q 版小胖虎挥手定格，**语音结束后 `0.5s` 内干脆结束**，零文艺拖沓。

---

## 五、可选升级：谷歌会员 Flow 零阻力替换通道

每次进入关 3A 生成《分镜编排表》时，自动在项目目录附带输出 `<project>/flow-upgrade-prompts.md`，包含每个镜头对应的：
1. `First Frame`：一张纯色 `#F8F6EF` 的 `1080×1920` 空白暖白纸图（`<project>/assets/stills/blank-paper.png`，自动用 `ffmpeg` 生成）；
2. `Last Frame`：已生成好的对应静帧 `<project>/assets/stills/shotXX.png`；
3. **Flow 图生视频英文 Prompt**（采用 `locked flat frontal camera`、`tactile 10–12 fps paper stop-motion assembly`、`rigid flat paper cutouts`、`hold final frame 0.8s`、`no camera drift/zoom/text/audio` 标准语法）。

**零阻力替换机制**：
- 平时不碰 Flow，直接靠阶段 A + B 一键出片；
- 如果某条重点爆款想给其中 2–3 个开场核心镜头换上真 AI 动态视频，只需把 Flow 生成的 5 秒无声 MP4 放到 `<project>/assets/clips/shot01.mp4`（同名覆盖对应静帧），HyperFrames 模板优先加载 `clips/shotXX.mp4`（无则回退 `stills/shotXX.png`），**重渲 1 次即完成升级，无需重配音、无需进剪映重新对字幕**。
