# 产业拆解视频

暗色黑金机构研报风财经/科技产业短视频全自动生产管线（Skill + 脚本 + 模板）。

## 核心能力
- **文案风控**：内置 `scripts/qc.py`（17 项定量 + 平台风控 + 固定签名自动质检）。
- **豆包 Seed-TTS 2.0 配音**：`scripts/vo_doubao.py` 默认锁定渊博小叔 2.0 提速版（`speech_rate=25` + `atempo=1.08` + `-15 LUFS` + 字级时间戳）。
- **BGM 与 7 轨电影级拟音**：`scripts/audio_master.py` 生成 A 小调低频氛围垫底 + `whoosh / ding / click / boom / stamp / marker / type` 七种拟音，支持核心反转前 `0.25s` BGM 真空静音。
- **防重样视觉体系与 2.0 升级标准（2026-12-06 定案）**：`references/component-library.md` 与 `references/v2-cinematic-spec.md` 内置 15 套组件、5 套视觉主题、**第 0 帧内置带公司名 3D 封面**、**画面极简少字铁律**（禁止复述口播与冗长脚注）、机械里程表滚轮数字、迪士尼物理砸章回弹、动态 SVG 硬件/液冷剖面、2.5D 倾斜暖纸档案（荧光笔 + 手绘红圈）及极简铜金 IP 徽标客串。
- **手机端可读性硬规范（2026-12-02 全局红线）**：`references/mobile-readability.md`（同步覆盖长版、短版快拆与胖虎的花房三大管线），强制全片最小字号 `≥28px`（`text_below_floor = 0`）、口播字幕 `44px`（单行 ≤15 字语义断句）、巨数字上限 `160px`、单列纵向大卡优先与高对比留白，确保手机竖屏 0.3 秒看清。
- **样板构建器**：`templates/build_v2_dark.py` 为 HyperFrames 3:4 暗色机构研报终端参考实现。

## 本地凭证配置（不入库）
将豆包语音大模型 API Key 写入 `~/.config/vo/doubao.env`（`chmod 600`）：
```bash
DOUBAO_API_KEY=你的API_Key
```

## 短版爆款分支（`short-viral/`）
仓库保留根目录原版「产业拆解视频」不变，同时在 [`short-viral/`](./short-viral/) 目录下提供独立的 **45–65 秒「产业快拆爆款视频」** Skill：
- **核心定位**：电视新闻级黑金包装（外壳）+ 单点锋利产业链拆解（内核），0 秒掐头直入冲突、0.5 秒干脆收尾、2–3 秒高频动效。
- **独立文档**：`short-viral/SKILL.md` 与 `short-viral/references/news-broadcast-pack.md`。
- **风控校验**：直接复用 `scripts/qc.py --tier short`（4 拍快拆结构，0 红放行）。

## 独立双号隔离分支：「胖虎的花房」（`panghu-huafang/`）
在 [`panghu-huafang/`](./panghu-huafang/) 目录下提供与「半只肥猫」**100% 彻底隔离**的全新账号趣味财经与手绘生产管线，适用于同平台双号矩阵运营（横屏 `16:9` / 竖屏 `9:16` 通吃）：
- **9 套零视频费主力视觉引擎 + 2 套备选**（全部纯 Canvas 2D / HyperFrames `hf-seek` 驱动，并强制第 0 帧内置带公司名封面）：
  - **4 套趣味爆款财经引擎（2026-12-06 新增）**：`comic-history`（黄铜钉纸偶搞笑漫画）、`rubber-hose`（1930s 橡皮管魔性动画）、`pixel-rpg`（16位像素 RPG 打怪财经）、`isometric-picture-book`（等距绘本微缩剧场）；
  - **4 套暖系手绘板书引擎**：`ipad-sketch`（平板速写）、`stick-explainer`（物理火柴人）、`marker-paper`（三色马克笔撕纸）、`sketchnote`（速写海报）；
  - **1 套日更萌趣 IP 引擎**：`q-doodle`（Q 版小胖虎蜡笔 2.5D 定格）+ 2 套 `3:4` 备选（逐笔白板 / 轻奢手账）。
- **女声配音**：`panghu-huafang/scripts/vo_panghu.py` 锁定豆包 Seed-TTS 2.0 **小何 2.0** 真人口语女声（`zh_female_xiaohe_uranus_bigtts`，`speech_rate=3`）。
- **合规与防串台校验**：`panghu-huafang/scripts/qc_panghu.py` 严守 L1 合规红线，并自动拦截一切 A 号口头禅；锁定干脆收口「这里是胖虎的花房，下期见。」。
