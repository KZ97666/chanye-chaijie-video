---
name: 产业拆解视频
description: 一站式生成高质感、强动效的财经/科技产业拆解短视频（默认 3:4 1080×1440，支持 9:16 抖音安全区）。不拘泥单一暗色，内置 5 套高级视觉主题（黑金研报 / 电路板 / 工程简报墙 / 杂志调查 / 蓝图拆解）+ 15 套防重样组件 + lemo-opuscar 电影级镜头与 3–5 秒动效铁律 + 豆包 Seed-TTS 2.0 渊博小叔提速版 + qc.py 17 项全绿质检 + HyperFrames 渲染验收。触发词：产业拆解视频、用产业拆解视频出片、用固定流程出片、做成产业拆解视频。
---

# 产业拆解视频 · 多风格电影级固定生产管线

本技能将「爆款文案风控 + 豆包 2.0 固定音色 + 5 套高级视觉主题轮换 + 15 套防重样组件 + 电影级镜头/动效语法 + HyperFrames 渲染」固化为可重复批量执行的标准产线。**不强制每期暗色，以画面精美、信息丰富、动效生动、贴合题材为最高标准。**

## 一、固定默认参数（除非用户当次明确覆盖）

| 项 | 默认锁定值 | 说明 |
|---|---|---|
| **默认画幅** | **`3:4`（`1080×1440`, 30fps）** | 视频号 / 小红书 / 公众号零遮挡通发；左右安全边距 `88–100px` |
| **抖音切换** | `9:16`（`1080×1920`, 30fps） | 仅主攻抖音时启用：左 `100px`、**右 `148px`**、顶 `210px`、底 `440px` 严格避让 UI |
| **配音引擎** | **豆包 Seed-TTS 2.0** | 脚本 `scripts/vo_doubao.py`，凭证读 `~/.config/vo/doubao.env` |
| **锁定音色** | `zh_male_yuanboxiaoshu_uranus_bigtts` | 渊博小叔 2.0，`speech_rate=25` + `atempo=1.08`（~290 字/分） |
| **音频响度** | **人声 `-15.0 LUFS / TP -1.5 dBTP`** | 终片成片实测须落在 `-14.5 ~ -16.5 LUFS`；金句前可留 `0.25s` 静默造反差 |
| **BGM 与音效** | 内置 3 首录音室级 BGM + 3 微音效 | 默认位于 `~/.agents/skills/产业拆解视频/assets/bgm/`：`01-tech-live.mp3`（科技硬件解说首选）/ `02-the-complex.mp3`（暗色深度调查）/ `03-inspired.mp3`（亮色简报/商业拆解），人声下压至 `data-volume="0.14"`（约 `-26 dB` 闪避），配 `whoosh / ding / click` 微音效 |
| **视觉主题库** | **5 套高级主题按题材轮换** | 黑金研报（暗）/ 电路板（暗）/ 工程简报墙（亮）/ 杂志调查（暖纸）/ 工业蓝图（蓝灰），相邻两期不撞风 |

---

## 二、标准五关执行流程（串行，不可跳关）

### 关 1 · 文案改写与 `qc.py` 全绿质检
1. 将用户丢入的原始文章/研报改写为 5 段口播稿（`【1 落差】`…`【5 封顶】`），严守 L1 红线：
   - **同一支视频点名上市公司 ≤2 家**（防“产业链股票清单”风控），其余换回零件/工序主语；
   - **盈利/估值口径 ≤1 次**（目标 0 次），用工程/可复算硬件账替代财报归因；
   - 剔除所有证券指向硬档词（拐点/爆发/估值等）、预测句式、站外导流、承诺性表述（如“保本”）、涉外对抗词；
   - 段 1 前 3 秒用泛用户秒懂的数字/反差钩（禁止报价式开头）；段 2 补齐至少 1 个“生活类比 + 划边界”；段 3 留可复算总账；段 5 落点在**东西/工序**，收口 = 三问自测 + 唯一金句 + 内容钩 + 固定签名。
2. 必跑脚本质检：
   ```bash
   python3 ~/.agents/skills/产业拆解视频/scripts/qc.py <script.md>
   ```
   必须 **0 红** 才允许进入关 2。

### 关 2 · 豆包 2.0 配音 + 字级时间戳 + 音频母带
1. 将 5 段口播稿拆成 `assets/audio/seg1.txt` ~ `seg5.txt`（英文缩写加空格如 `A I` 防误读）。
2. 逐段调用豆包 2.0 生成标准化 `-15 LUFS` 音频与字级时间戳 JSON：
   ```bash
   python3 ~/.agents/skills/产业拆解视频/scripts/vo_doubao.py assets/audio/seg1.txt -o assets/audio/seg1.mp3 --json assets/audio/seg1.json
   ```
3. 生成 A 小调 BGM 与 3 种微音效（如已有自定义商用 BGM 则直接复用）：
   ```bash
   python3 ~/.agents/skills/产业拆解视频/scripts/audio_master.py --bgm assets/audio/bgm.mp3 --sfx-dir assets/sfx --duration <总秒数+5>
   ```

### 关 3 · 防重样组件选型 + 3–5 秒动效场景搭建
1. **必读 `references/component-library.md` 与 `references/motion-vocabulary.md`**：
   - 从 5 套主题 + 15 套组件（`T01–T15`）中按每段逻辑挑出最匹配的组合，**禁止与上一期项目使用同一套主模板组合**；
   - 分镜动效直接调用 `motion-vocabulary.md` 的专业语法（如 `Overview-to-Detail`、`Spotlight Dim & Focus`、`Blur-in`、`3D Card Flip`、`Stamp Slam + Impact Shake`、`Light Sweep`、`Trim Paths`、`Marching Ants`、`Pattern Interrupt`），入场首选 `Expo Out` / `Back Out`；
   - 严守对应画幅的**上下左右安全边距**（3:4 左右 `88–100px`；9:16 左 `100px` 右 `148px` 顶 `210px` 底 `440px`）；
   - **3–5 秒一拍铁律**：借助豆包字级时间戳，确保每 3–5 秒都有一次明确元素动效（SVG 走线绘制、进度条生长、矩阵点亮、卡片吸附入场、唯一金色高亮切换），绝不出现超过 5 秒的静止画面。
2. 如用户提供封面图，挂载 `compositions/cover.html` 放于 `0.00–0.60s`，保证第 0 帧即完整封面。
3. 使用 HyperFrames 规范（`index.html` + `compositions/*.html` + `compositions/captions.html`），所有动画一律用 `gsap.fromTo`。

### 关 4 · 静态 Lint + 关键帧视觉验收
1. 运行 `hyperframes check --json`，确保 `lint.errorCount === 0`。
2. 运行 `hyperframes snapshot <project> --at <覆盖封面与全部5段的7个时间点> --out snapshots`，并用 `read_file` 逐张核验 `contact-sheet.jpg` 及重点单帧：
   - 有无文字贴边/超出左右安全区？
   - 有无 SVG 图形与文字重叠、单字孤行换行、数字被裁切？
   - 发现任何瑕疵必须先修再渲染。

### 关 5 · 渲染成片 + 最终响度校验
1. 渲染 30fps MP4：
   ```bash
   hyperframes render <project> -o <project>/output-dark-3x4.mp4 --fps 30
   ```
2. 用 `ffmpeg loudnorm` 实测最终 MP4 响度，确认落在 `-14.5 ~ -16.5 LUFS`、真峰值 ≤ `-1.0 dBTP` 后交付成片链接与关键帧总览。
