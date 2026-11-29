---
name: finance-dark-video
description: 一站式生成暗色黑金机构研报风财经/科技产业短视频（默认 3:4 1080×1440，支持 9:16 抖音安全区）。完整固化 5 关流水线：爆款文案 V3.9.1 改写与 qc.py 17 项全绿质检 → 豆包 Seed-TTS 2.0 渊博小叔提速版（字级时间戳 + -15 LUFS）→ A 小调 BGM 闪避与 3 种微音效 → 15 套防重样暗色组件 + 3–5 秒强动效节拍 → HyperFrames 渲染与关键帧视觉验收。触发词：用暗色财经流程做视频、做成暗色研报视频、用固定流程出片、finance-dark-video。
---

# 暗色黑金机构研报短视频 · 固定生产管线

本技能将「爆款文案风控 + 豆包 2.0 固定音色 + 暗色机构研报视觉 + 防重样组件库 + 3–5 秒高密度动效 + HyperFrames 渲染」固化为可重复批量执行的标准产线。

## 一、固定默认参数（除非用户当次明确覆盖）

| 项 | 默认锁定值 | 说明 |
|---|---|---|
| **默认画幅** | **`3:4`（`1080×1440`, 30fps）** | 视频号 / 小红书 / 公众号零遮挡通发；左右安全边距 `88–100px` |
| **抖音切换** | `9:16`（`1080×1920`, 30fps） | 仅主攻抖音时启用：左 `100px`、**右 `148px`**、顶 `210px`、底 `440px` 严格避让 UI |
| **配音引擎** | **豆包 Seed-TTS 2.0** | 脚本 `scripts/vo_doubao.py`，凭证读 `~/.config/vo/doubao.env` |
| **锁定音色** | `zh_male_yuanboxiaoshu_uranus_bigtts` | 渊博小叔 2.0，`speech_rate=25` + `atempo=1.08`（~290 字/分） |
| **音频响度** | **人声 `-15.0 LUFS / TP -1.5 dBTP`** | 终片成片实测须落在 `-14.5 ~ -16.5 LUFS` |
| **BGM 与音效** | A 小调低频氛围垫底 + 3 微音效 | 若项目 `assets/bgm/` 有用户自定义商用 MP3 则优先使用并做人声闪避；切节 `whoosh` / 数字 `ding` / 清单 `click` |
| **视觉体系** | 深海炭黑 `#081018` + 暖金 `#e5b567` | 顶栏 + 巨型编号水印 + 细网格 + 暗色嵌套卡 + 左金条字幕框 + 底部 5 节进度条/时间码 |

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
   python3 ~/.agents/skills/finance-dark-video/scripts/qc.py <script.md>
   ```
   必须 **0 红** 才允许进入关 2。

### 关 2 · 豆包 2.0 配音 + 字级时间戳 + 音频母带
1. 将 5 段口播稿拆成 `assets/audio/seg1.txt` ~ `seg5.txt`（英文缩写加空格如 `A I` 防误读）。
2. 逐段调用豆包 2.0 生成标准化 `-15 LUFS` 音频与字级时间戳 JSON：
   ```bash
   python3 ~/.agents/skills/finance-dark-video/scripts/vo_doubao.py assets/audio/seg1.txt -o assets/audio/seg1.mp3 --json assets/audio/seg1.json
   ```
3. 生成 A 小调 BGM 与 3 种微音效（如已有自定义商用 BGM 则直接复用）：
   ```bash
   python3 ~/.agents/skills/finance-dark-video/scripts/audio_master.py --bgm assets/audio/bgm.mp3 --sfx-dir assets/sfx --duration <总秒数+5>
   ```

### 关 3 · 防重样组件选型 + 3–5 秒动效场景搭建
1. **必读 `references/component-library.md`**：
   - 从 15 套暗色组件（`T01–T15`）中按每段逻辑挑出最匹配的组合，**禁止与上一期项目使用同一套主模板组合**；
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
