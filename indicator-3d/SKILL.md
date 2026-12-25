---
name: 指标
description: 「指标老掌柜」独立新号专属 2.0 黑棚真 3D 电影级技术指标科普短视频流水线（黑棚新片 9:16 正片、3:4 主页封面，旧片保留原画幅，24fps，与半只肥猫/逻辑黑箱/胖虎的花房 100% 彻底隔离）。内置 Blender 4.5 多机位黑棚真 3D 渲染规范、分段配音与时间轴、极简封面、原尺寸抽帧、逐项复核和本地封版。触发词：指标、用指标做、指标老掌柜、指标视频、做指标、3D指标、下一期指标、均线视频、KDJ视频、MACD视频、BBI视频、BOLL视频、RSI视频、成交量视频、K线视频。
---

# 指标老掌柜 · 2.0 黑棚真 3D 电影科普流水线

## 黑棚新片入口

「指标老掌柜」新制黑棚 3D 片、第一集复刻和后续集数使用[竖屏制作手册](templates/black-studio-3d/vertical/README.md)及[第一集复盘](templates/black-studio-3d/vertical/EP01.md)。用户指定的版本优先。下方 2.0 的五幕、3:4 正片、双行标题、路线图、卡片、音速和固定配乐仅用于原有工程，不套进黑棚竖屏版。其他版本的文件和调用方式保持原样。

- 先写本集禁做、锁定和允许修改范围。黑棚新版使用 1080×1920 / 24 fps，独立 1080×1440 主页封面，片头 12 帧。首句直接提问。以用户已经确认的 01《K 线》大壹终版为基准。
- 在本技能目录运行 `python3 templates/black-studio-3d/vertical/production.py --help`。新集用 `init`，默认离线。付费授权限本集、指定分段。单句改动用局部补录，区分词时和实际发音。
- 技术检查后必须看原尺寸关键帧、听终混、复核模拟数和发布口径，人工记录与成片校验值一起保存。禁止自动发布。

## 以下为原有版本的使用说明

> **【最高红线 · 逐条一票否决】**
> 0. **先让观众 1 秒看懂，再谈 3D 炫酷（最高第一铁律 · 2026-12-16 定案）**：任何指标科普**必须首先忠实还原国内看盘软件（同花顺 / 东方财富 / 通达信）里的原生指标图结构与配色记忆**（例如 KDJ 副图必须画出 **白 K / 黄 D / 紫 J 三条线 + `0/20/50/80/100` 轨道**），**严禁为了炫技强行改成脱离软件原图的圆形压力表、仪表盘或 30° 侧斜黑板展示柜**！所有 3D 材质、打光和隐喻（如「10 层小楼算 RSV」「红绿拔河」）只用来增强清晰度，绝不可喧宾夺主让观众看不懂。
> 1. **双视觉官方路线可选（彻底清理中间废版，仅保留这两套标准）**：
>    - **版本 A · 水晶图解版（Crystal Edition · `templates/crystal-edition/`）**：对标《01 · K 线》与《04 · KDJ v8》，深蓝暗夜网格 + 3D 晶体斜角柱 / 立体金属管 + 发光胶囊直标 + 2×2 速记卡 + 双剧本对比；**优势：极致清晰、出片极快，适合日更测流**；
>    - **版本 B · 无背板黑棚真 3D 电影版（Black-Studio 3D · `templates/black-studio-3d/`，默认推荐）**：对标《03 · 均线》与《04 · KDJ v9》，**彻底去掉黑板与展示柜**，直接用 Blender 4.5 漆面红绿柱 + 拉丝金属悬空曲线 + 镜面黑曜石底座柔光，融合清晰直标 HUD、2×2 速记卡与双剧本对比；**优势：既有 0.2 秒看懂的直视清晰度，又有电影级实拍金属高级感**。
>    - 两条路线均**严禁静态图片位移冒充视频**、**严禁出现 >1.5s 纯黑等待空档**（第 1 帧即有主模型入镜起动，单镜头视觉推进 `≤ 4s`）。
> 2. **品牌锁定 `指标老掌柜` & 四号彻底隔离 & 零违规**：全片画面、口播、路线图、标签永久锁定 **`指标老掌柜`**，严禁出现旧名 `速通指标` 及串台号名（`半只肥猫 / 逻辑黑箱 / 胖虎的花房 / 北冥`）；100% 实算虚拟数据；左上角常驻 `本视频仅为知识科普，不构成任何投资建议`（`≥28px`）；零荐股/零代码/零财经敏感标签。细则见 [compliance-and-viral-dna.md](./references/compliance-and-viral-dna.md)。
> 3. **小白可读性与反工程感双底线**：无框就地细引线标注必须满足 **双行基线间距 `≥ 1.34 × fs`（净空隙 `≥ 14px`）**、**单帧标注 `≤ 3` 处**、**文字绝不压 3D 模型/线体/光环**、**全片 `≥ 30%` 高潮镜头撤掉顶部标题栏（告别套头翻页感）**、**顶栏与画面绝不双写同一数字**、**结尾不与字幕重字**。详见 [cinema-2.0-hud-and-blender-spec.md](./references/cinema-2.0-hud-and-blender-spec.md)。
> 4. **传播力与惊喜感（开工前 60 秒过蓝图）**：套用 [CREATIVE-EXCELLENCE.md](../_video-core/docs/CREATIVE-EXCELLENCE.md) 6 格蓝图——开场 3 秒用散户踩坑直觉暴击、中段用专属 3D 物理隐喻让小白 1 秒豁然开朗、后段给「清醒冷水盲区」与 1 句 `≤20 字` 饭桌口诀，严禁做成平淡教科书。

---

## 一、系列总览与参考素材索引

| 期号 | 指标 | Slug | 状态 / 成品路径 | 本机参考素材（如存在） | 2.0 标志性黑棚真 3D 物理剧场（反模板轮换） |
|---|---|---|---|---|---|
| **01** | K 线 | `kline` | ✅ 1.0 已完成 (`ai-indicator-kline-ep01`) | `~/Downloads/mmexport1797063701372.mp4` | 垂直拔河剧场 + 红绿低高开魔术 |
| **02** | 成交量 | `vol` | ✅ 1.0 已完成 (`ai-indicator-vol-ep02`) | `~/Downloads/mmexport1797063683721.mp4` | 3D 金属雕塑天平 + 柜台成交剧场 |
| **03** | 均线 (MA) | `ma` | ✅ **2.0 电影版定稿** (`ai-indicator-ma-ep03-v2`) | `~/Downloads/mmexport1797063666595.mp4` | 5 日齿轮滑动传送带 + 20 日悬臂梁 + 多空/金死叉 3D 金属轨 |
| **04** | KDJ | `kdj` | ✅ **2.0 定稿（双版留档：水晶版 + 无背板黑棚真 3D 版）** (`ai-indicator-kdj-ep04-v2`) | `~/Downloads/mmexport1797063605413.mp4` | 看盘软件原生 KDJ 副图（白 K / 黄 D / 紫 J + 0–100 悬空金属轨）+ 10 层小楼 RSV 拆解 + 2×2 信号卡 + 震荡/单边钝化对比 |
| **05** | MACD | `macd` | ✅ V2 已完成 (`ai-indicator-macd-v2`) | `~/Downloads/mmexport1797063632051.mp4` | 双车竞速快慢线 + 3D 棱柱动能天梯 |
| **06** | BBI | `bbi` | ⏳ 待制作（2.0） | `~/Downloads/mmexport1797063648757.mp4` | 四线合一黄铜熔炉 + 单轨巡航护城河 |
| **07** | 组合框架 | `combo` | ⏳ 待制作（2.0） | 无（总复习原创） | 趋势 × 位置 × 动能 × 量能 四维机械控制台 |
| **扩展** | BOLL / RSI / WR 等 | 自定义 | 按需调用（2.0） | 按用户提供或原创 | 为每期定制专属黑棚机械物理隐喻 |

> **跨期防撞脸铁律**：相邻两期必须在 **封面构图母版**（A 巨柱压顶悖论 / B 机械仪表破框 / C 双轨立体交锋 / D 弹簧张力剖面）、**辅助主光色相**（金紫红 / 青橙金 / 翠蓝金 / 琥珀红）与 **核心 3D 物理道具** 三大维度显著区分，绝不做双胞胎视频。

---

## 二、2.0 七步标准执行流程（端到端）

### 第 1 步：一键 2.0 脚手架建项 + 参考拆解
1. 运行 2.0 脚手架（自动创建 `blender/`、`assets/video/`、`assets/audio/`、`sfx/`、`compositions/`、`tools/`，预置 `blender_studio_lib.py`、双段电影 BGM、2.0 无框 `hud.html`、极简 2 行 `cover.html`、`captions.html`、`gen_vo.py`、`master_mp4.py`）：
   ```bash
   python3 ~/.gemini/config/skills/指标/scripts/scaffold_indicator.py --ep <期号> --slug <英文短名> --title "<指标中文名>"
   ```
2. 若上表或用户提供参考片，仅抽取其教学逻辑骨架，**必须 100% 重写虚拟价格/数值、生活比喻与口播句式**（4-gram 重复率 `< 15%`）。

### 第 2 步：实算虚拟数据 + 5 幕锐利口播稿（3.5–4.5 分钟）
1. 编写 `tools/build_data.py` → 输出 `assets/ind_data.js`：用 **100% 全新虚拟价格/指标序列**严格按数学公式精确验算，画面上每一个数字必须可倒推复算。
2. 编写 `script.md`（**`1,350–1,600` 字，成片约 `3.5–4.5` 分钟**）：
   - **强制 5 幕格式**：用 `【1 ...】` 至 `【5 ...】` 分幕，**每幕口播严格控制在 `35–58 秒`（约 `220–360` 字）**，从根源杜绝豆包 TTS 长段词级时间戳截断；
   - **语感与结构**：犀利幽默真人唠嗑体，开场 3 秒反直觉暴击 + 中段 7 秒极速路线图 + 标志性物理拆解 + 经典形态直给 + 清醒冷水盲区 + 丝滑下期预告；
   - **读音与口语化**：口播写中文读法（如 `百分之二十八`、`三十五块六`），在 `gen_vo.py` 的 `DISPLAY_SUBS` 中统一映射为阿拉伯数字字幕；全篇跑零违禁词扫描。

### 第 3 步：豆包 3.0 大壹配音 + 字幕精修 + 电影级双段 BGM & CC0 实录机械拟音
1. 更新 `tools/gen_vo.py` 中的 `DISPLAY_SUBS` 与 `KEYWORDS` 并运行（联网读取 `~/.config/vo/doubao.env`，需沙箱外放行）：
   ```bash
   python3 <proj>/tools/gen_vo.py
   ```
   核对脚本输出的 **词级截断审计**（确认 5 段末尾静音差 `gap < 1.5s`，零截断）。
2. 拉取 **Openverse CC0 真实物理拟音**（`fetch_cc0_foley.py` 下载并起音裁剪，如机械棘轮、金属撞击、表盘拨针、低频重击、弹簧拉伸等；严禁代码合成廉价电子哔哔音）。
3. 编写并运行 `tools/polish_and_mix.py`（沙箱内纯本地）：
   - 精修 `assets/captions.js`（`0` 重叠、`0` 跨词劈断、`0` 残余句末标点，单行 `≤ 15` 字）；
   - 按 `timeline.json` 真实词时间点精确铺设 `assets/audio/sfx_real_cc0.wav`；
   - 合成 `assets/audio/bgm_cinema.mp3`（`02-the-complex.mp3` → `05-industrial-cinematic.mp3` 交叉淡化 + 手机扬声器人声让位 EQ `700Hz -3.5dB` / `2.2kHz -5.5dB` / `7.2kHz lowpass` + 4 处核心金句/冷水前 `0.28s` 真空静音）。

### 第 4 步：Blender 4.5 真 3D 黑棚渲染（先样镜定型，再全片 5 幕）
1. **【闸门 A · 样镜定型审】**：先用 `/Users/leo/Applications/Blender-4.5.17.app/Contents/MacOS/Blender`（需沙箱外调用 Apple Silicon Metal GPU）渲出 **封面无字 3D 主图 `assets/cover_3d_raw.png`** + **第 1 幕核心难镜单帧**，确认黑棚打光、金属/玻璃 PBR 质感、斜角透视机位、无鼓包/无灰线后，再批量渲染全部 5 幕 `assets/video/scene01..05.mp4`（`1080×1440 · 24fps · EEVEE Next · AgX - High Contrast · samples=8`）。
2. **零黑屏铁律**：每一幕 Blender 脚本第 1 帧必须已有打光主体在画面内运动，**严禁前段空黑等待**；每幕内部须设计 `2–4` 个景别/机位推拉切换，严禁单机位呆站。

### 第 5 步：极简 2 行封面 + 2.0 无框小白标注 HUD + `index.html` 组装
1. 完善 `compositions/cover.html`（黑棚大硬件、纯黑单暖金阶梯/流光粒子线与极简双行标参考 [COVER-DESIGN-PLAYBOOK.md](../_video-core/docs/COVER-DESIGN-PLAYBOOK.md) V2.1 的 `07/08/13` 号参考图，严禁彩虹多色圈、蓝紫光污染与左上角主标贴边被置顶遮字）：底图挂 `assets/cover_3d_raw.png`，居中 `1080×1080` 安全区内仅放 **`期号徽章 + 指标老掌柜` + 2 行巨字主标题（`100–122px`）+ 最多 `2–3` 个极简数值角标**；用 `hf-seek` 在 `0.52–0.80s` 平滑淡出（禁 GSAP opacity 补间）。
2. 完善 `compositions/hud.html`（严格遵守 [cinema-2.0-hud-and-blender-spec.md](./references/cinema-2.0-hud-and-blender-spec.md)）：
   - 全片 **`≥ 30%` 高潮画面撤掉 `drawEditorialHeader` 顶栏**，以纯黑棚 3D 构图 + 精炼就地细引线释放呼吸感；
   - 凡出现多条线/多道具/对比柱，必须给小白**直接就地标清名称 + 数字/白话含义**，但**单帧严格 `≤ 3` 处标注**；
   - 顶栏大数与就地标注**绝不双写同一数字**；结尾若字幕出现 `指标老掌柜`，画面绝不叠加重复金字；
   - 路线图与金句黑幕全幅覆盖 `0, 0, 1080, 1440`（并重绘左上角免责声明），消除底部硬缝。
3. 更新 `index.html`：准确填入 5 幕视频与音频的 `data-start` / `data-duration`（音频时长留 `0.05s` 安全余量，BGM `0.16`，CC0 拟音 `0.88`，人声 `1.0`）。

### 第 6 步：合约检查 + 全状态原图红队一票否决（闸门 B）
1. 合约检查（沙箱外）：
   ```bash
   cd <proj> && npx hyperframes check --json
   ```
   确认 `"ok": true` 且 `0 errors`。
2. **全状态原图抽帧（绝不只看 9 宫格缩略图！）**：把全片**每一个 HUD 切换状态**的时间点一次性全部抽成原尺寸 `1080×1440` PNG（通常 `18–24` 帧），同时导出独立封面 `cover.png`：
   ```bash
   cd <proj> && npx hyperframes snapshot --no-end --at 0,<全部HUD状态秒数列表> -o qc_full && cp qc_full/frame-00-at-0s.png cover.png
   ```
3. **【闸门 B · 号主发片一票否决审】**：用 `read_file` **逐张原尺寸审看全部抽帧**，按清单逐条清零：
   - 零黑屏空档（每帧均有清晰 3D 主体）；
   - 零双行挤贴（`drawTag` 净空隙 `≥ 14px`）；
   - 零文字压 3D 线体/光环/窄柱/表盘外圈，引线精准落位；
   - 全片 `≥ 30%` 镜头无顶栏、无顶栏与画面数字双写、单帧标注 `≤ 3` 处、结尾无重字；
   - 站在号主视角自问「如果这是我自己的号，我会不会点发布？」——有任何一项不过关立刻判 `REWORK` 调完复抽，全部通过再渲染。

### 第 7 步：24fps 流式渲染 + `-15.5 LUFS` 两遍母带封装 + 成品抽帧验收
1. 渲染（沙箱外，Apple Silicon GPU 约 2 分钟）：
   ```bash
   cd <proj> && npx hyperframes render --output raw_render.mp4
   ```
2. 两遍线性响度母带封装 + 直接从最终 MP4 抽帧验收（纯本地沙箱运行）：
   ```bash
   python3 <proj>/tools/master_mp4.py \
     --in <proj>/raw_render.mp4 \
     --out <proj>/output-<slug>-ep<ep>-v2-cinema-3x4.mp4 \
     --verify 0.05,<关键高潮秒1>,<关键高潮秒2>,<关键高潮秒3>,<结尾秒>
   ```
   确认 **`-15.5 LUFS ± 0.2 dB`、`TP <= -1.3 dB`、`+faststart`**，并用 `read_file` 复核最终 MP4 抽出的验证帧后交付（附 clickable `file://` 链接 + 单行 5 标签发布文案 + 诚实的执行审核裁决与未验证项说明）。

---

## 三、常见避坑速查

- **Blender 4.5.17 本机路径**：`/Users/leo/Applications/Blender-4.5.17.app/Contents/MacOS/Blender`（必须沙箱外运行以启用 Metal GPU；`samples=8` 单帧约 `0.45–0.70s`）。
- **沙箱边界拆分**：需要 `BypassSandbox: true` 的仅限 `gen_vo.py`、`fetch_cc0_foley.py`、`Blender`、`npx hyperframes check/snapshot/render`；`build_data.py`、`polish_and_mix.py`、`ffmpeg`、`master_mp4.py` 一律留在沙箱内纯本地执行。
- **Python 3.9 f-string 反斜杠报错**：macOS 默认 Python 3.9 禁止在 `{...}` 内写 `\"`，字典取值先赋局部变量。
- **禁止 `script.md` 合并成 1 段**：必须使用 `【1 标题】`..`【5 标题】`，不要只写 `##`；单段不超过 `58s` 防豆包词级截断。
- **HyperFrames snapshot 参数**：精确时间点用 `--no-end --at 0,10,20...`（不是 `--frames`）。
