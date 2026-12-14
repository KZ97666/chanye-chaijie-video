---
name: 指标
description: 一站式生产抖音/竖屏 3:4「3D 立体图解技术指标」幽默科普短视频（独立新号专属，与半只肥猫/逻辑黑箱/胖虎的花房 100% 彻底隔离）。内置全套 3D 发光水晶柱体/K线/雕塑天平/发光曲线/火柴人剧场引擎、一键项目脚手架、豆包 3.0 大壹三情绪真人化配音、三段式交叉淡化 BGM + 定制拟音、防查重虚拟数据体系、红队抽帧质检与 -15.5 LUFS 母带封装。触发词：指标、用指标做、速通指标、指标视频、做指标、3D指标、下一期指标、均线视频、KDJ视频、MACD视频、BBI视频、BOLL视频、RSI视频、成交量视频、K线视频。
---

# 指标 · 3D 立体图解技术指标视频工业流水线

> **【最高红线】**
> 1. **严禁静态图片位移/Ken Burns 冒充视频**：每一幕必须使用 `indicator_3d_engine.js` 的真实 3D 水晶挤压、曲线生长、物理阻尼、动态火柴人表演与实时数据变化驱动，单镜头视觉推进间隔 `≤ 4 秒`。
> 2. **三号彻底隔离 & 零违规**：本流程专供独立新号，画面/口播/标签绝不出现 `半只肥猫`、`逻辑黑箱`、`胖虎的花房`、`北冥`；100% 虚拟仿真数据，左上角常驻 `本视频仅为知识科普，不构成任何投资建议`（`≥28px`）；零荐股/零导流/零实盘代码/零财经敏感标签。详细红线与爆款结构见 [compliance-and-viral-dna.md](./references/compliance-and-viral-dna.md)。

---

## 一、系列总览与参考素材索引

| 期号 | 指标 | Slug | 状态 / 成品路径 | 本机参考素材（如存在） | 标志性 3D 剧场（反模板轮换） |
|---|---|---|---|---|---|
| **01** | K 线 | `kline` | ✅ 已完成 (`ai-indicator-kline-ep01`) | `~/Downloads/mmexport1797063701372.mp4` | 垂直拔河剧场 + 红绿低高开魔术 |
| **02** | 成交量 | `vol` | ✅ 已完成 (`ai-indicator-vol-ep02`) | `~/Downloads/mmexport1797063683721.mp4` | 3D 金属雕塑天平 + 二手球鞋柜台握手剧场 |
| **03** | 均线 (MA) | `ma` | ⏳ 待制作 | `~/Downloads/mmexport1797063666595.mp4` | 5 日滑动窗口传送带 + 遛狗牵引绳/多空排列剧场 |
| **04** | KDJ | `kdj` | ⏳ 待制作 | `~/Downloads/mmexport1797063605413.mp4` | 0–100 弹簧压力舱 + 超买超卖钝化警报器 |
| **05** | MACD | `macd` | ✅ V2 已完成 (`ai-indicator-macd-v2`) | `~/Downloads/mmexport1797063632051.mp4` | 双车竞速快慢线 + 3D 棱柱动能衰减天梯 |
| **06** | BBI | `bbi` | ⏳ 待制作 | `~/Downloads/mmexport1797063648757.mp4` | 4 条均线四合一熔炉 + 单线巡航护城河 |
| **07** | 组合框架 | `combo` | ⏳ 待制作 | 无（总复习原创） | 趋势 × 位置 × 动能 × 量能 4 维作战仪表盘 |
| **扩展** | BOLL / RSI / WR 等 | 自定义 | 按需调用 | 按用户提供或原创 | 为每期定制专属物理隐喻剧场 |

> **跨期防撞脸铁律**：相邻两期必须在 **封面构图母版**（A 垂直对决 / B 巨柱悖论 / C 发光双曲线 / D 仪表盘破框）、**辅助高光色相**（金红 / 青金 / 紫青 / 翠金）与 **核心 3D 剧场道具** 三大维度做出明显区分，绝不做双胞胎视频。

---

## 二、七步标准执行流程（端到端）

### 第 1 步：一键脚手架建项 + 参考拆解（如有参考片）
1. 运行脚手架直接生成完整工程目录（自动拷贝 `indicator_3d_engine.js`、`gsap.min.js`、三段 BGM、`stage.html`、`captions.html`、`gen_vo.py`、`master_mp4.py`）：
   ```bash
   python3 ~/.gemini/config/skills/指标/scripts/scaffold_indicator.py --ep <期号> --slug <英文短名> --title "<指标中文名>"
   ```
2. 若上表或用户指定了参考视频，先抽音轨 + 24 格分镜图学习其教学逻辑骨架，**但必须彻底重写所有数字、比喻与口播句式**（4-gram 重复率 `< 15%`）。

### 第 2 步：生成全新虚拟仿真数据 + 幽默 7 幕口播稿
1. 编写 `tools/build_data.py` → 输出 `assets/ind_data.js`：用 **100% 全新虚拟价格/数值** 精准验算公式（如 MA5/MA10/MA20、K/D/J、BBI 等），确保画面上每一个数字经得起数学倒推。
2. 编写 `script.md`（约 `1,750–2,000` 字，成片 `5–6` 分钟）：
   - **强制分段格式**：必须使用 `【1 ...】` 至 `【7 ...】` 作为幕标题（`vo_batch.parse_script_sections` 识别此格式，禁止只写 `##` 导致合并成单段！）；
   - **语感要求**：风趣幽默诙谐、像真人老友聊段子科普，先讲生活直觉再给术语，每期必含 1–2 个高共鸣生活类比 + 1 盆清醒冷水盲区 + 丝滑下期预告；
   - **数字口语化**：口播稿写中文读法（如 `百分之五`、`十八块九`、`十二万手`），在 `gen_vo.py` 的 `DISPLAY_SUBS` 里统一映射为阿拉伯数字字幕显示；
   - 写完立刻跑一遍违禁词扫描（零 `北冥 / 粉丝群 / 抄底 / 逃顶 / 必涨 / 荐股 / 关注我 / 死穴 / 反派 / 硬核 / 涨停`）。

### 第 3 步：豆包 3.0 大壹三情绪配音 + 字幕精修 + 三段式混音
1. 更新 `tools/gen_vo.py` 内的 `DISPLAY_SUBS` 和 `KEYWORDS`，运行配音（涉及读取 `~/.config/vo/doubao.env` 与豆包联网接口，需按沙箱规则放行）：
   ```bash
   python3 <proj>/tools/gen_vo.py
   ```
2. **逐条审计 `assets/captions.js`**：打印全部字幕检查跨词劈断（如 `把常/见`、`为什/么`）、句尾滞留短词（如 `，第一`、`，第二种`、`，好`）及时间重叠。
3. 编写 `tools/polish_and_mix.py`（沙箱内纯本地执行）：
   - 修复全部不自然断句，保证 `0` 重叠、`0` 破折号劈字；
   - 按 `timeline.json` 精确时间点合成 `assets/audio/sfx.wav`（转场 whoosh、数据跳动 bell、剧场拍手/弹跳 pop、金句与冷水 sub drop）；
   - 将 `bgm1_witty.mp3`（Act 1–3）→ `bgm2_mid.mp3`（Act 4–5）→ `bgm3_end.mp3`（Act 6–7）用 `2.5s` 三角交叉淡化 + `2.4kHz -3dB` 人声让位 + 4 处金句前 `0.24s` 真空静音合成为 `bgm_3stage.mp3`。

### 第 4 步：编写内置第 0 帧封面 + 7 幕 3D 动画 + `index.html`
1. 编写 `compositions/cover.html`：
   - 必须使用 `hf-seek` 监听控制 `#cover-wrap` 透明度（`t <= 0.56` 为 `1`，`0.56–0.86s` 平滑淡出至 `0`；**严禁使用 GSAP `opacity 1→0` 补间**）；
   - 所有主标题（`≥ 84–106px`）、期号徽章与 3D 视觉主体严格落在中心 `1080×1080` 安全框内（`y: 180..1260, x: 84..996`）。
2. 编写 `assets/act01.js`..`assets/act07.js`（单文件保持精炼 `≤ 250` 行）：
   - 严格按 `timeline.json` 真实起止秒与逐字时间点驱动动画；
   - Act 3 调用 `IND.drawSeriesRoadmap(g, t, prog, <当前期号>)`；
   - 凡涉及阴影（`shadowBlur / shadowColor`）必须用 `g.save() / g.restore()` 严格隔离，杜绝文字重影；
   - 卡片内文字与边框保持充足呼吸边距（`padding ≥ 20px`），正文物理字号 `≥ 28px`，绝不压扁挤字。
3. 编写 `index.html`：
   - 每个 `data-composition-src` 宿主 `<div>` 必须同时声明 `data-composition-id`；
   - `<audio data-duration="...">` 设为实际 MP3 时长减去 `0.05s`（防止 `clip_media_fit` 告警）；
   - BGM 音量 `0.14`，SFX 音量 `0.54`，人声 `1.0`。

### 第 5 步：HyperFrames 合约检查 + 红队抽帧质检与返工（一票否决）
1. 合约检查（需启动无头 Chrome，按沙箱规则放行）：
   ```bash
   cd <proj> && npx hyperframes check --json
   ```
   必须确认 `"ok": true` 且 lint / runtime / layout / contrast / audio **0 errors**。
2. 抽取覆盖全片所有关键幕与转折点的 `20–24` 帧 + 导出独立封面 `cover.png`：
   ```bash
   cd <proj> && npx hyperframes snapshot --at 0,<关键时间点列表> --out qc_frames && cp qc_frames/frame-00-at-0s.png cover.png
   ```
3. **强制红队自检**：用 `read_file` 通看全部 `contact-sheet-*.jpg` **外加至少 4 张原尺寸 `1080×1440` PNG**（必含封面、核心剧场帧、四宫格帧、盲区帧），严查：
   - 卡片/胶囊是否贴边、挤字、压柱子、遮挡人物手牌；
   - 划线/箭头/虚线是否精准对齐；
   - 是否存在大块死黑空洞或扁平塑料感组件（若某组件显单薄，立刻升级为 3D 雕塑/水晶立体件）；
   - 发现任何瑕疵必须修改后**针对修改帧复抽验证通过**，才能进入渲染！

### 第 6 步：流式渲染 + `-15.5 LUFS` 两遍母带封装
1. 单 Worker 流式渲染（零磁盘临时帧膨胀，Mac GPU 约 4 分钟）：
   ```bash
   cd <proj> && npx hyperframes render --fps 30 --workers 1 -o raw_render.mp4
   ```
2. 运行两遍线性响度母带脚本（纯本地沙箱运行）：
   ```bash
   python3 <proj>/tools/master_mp4.py --in <proj>/raw_render.mp4 --out <proj>/output-<slug>-ep<ep>-3d-3x4.mp4 --verify 0.05,<高潮秒1>,<高潮秒2>
   ```
   确认最终成片 **`-15.5 LUFS ± 0.2 dB`、`TP <= -1.5 dB`**，并用 `read_file` 审看从成品 MP4 直接抽出的验证帧。

### 第 7 步：标准交付格式
向用户交付时必须包含：
1. 可点击 `file://` 链接：最终母带成片 MP4、独立封面 `cover.png`、口播稿 `script.md`、核心引擎文件；
2. 一键复制单行抖音发布文案：`<爆款反常识标题> #标签1 #标签2 #标签3 #标签4 #标签5`（严格 5 个非财经敏感标签）；
3. 简明「反对者红队质检与返工记录」。

---

## 三、常见避坑速查

- **Python 3.9 f-string 反斜杠报错**：macOS 默认 Python 3.9 禁止在 `{...}` 内写 `\"`，字典取值先赋局部变量再格式化。
- **`script.md` 合并成 1 段**：必须用 `【1 标题】`..`【7 标题】`，不要用 `##`。
- **Chrome 启动 `SIGTRAP` / 缺 `DOUBAO_API_KEY`**：`gen_vo.py`、`npx hyperframes check/snapshot/render` 需在沙箱外运行；`build_data.py`、`polish_and_mix.py`、`master_mp4.py` 全部留在沙箱内纯本地运行。
- **挂新账号名**：只需在 `index.html` 加一行 `<script>window.__BRAND_NAME = "你的号名";</script>`，系列路线图与片尾即刻全局生效。
