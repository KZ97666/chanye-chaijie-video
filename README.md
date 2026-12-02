# 产业拆解视频

暗色黑金机构研报风财经/科技产业短视频全自动生产管线（Skill + 脚本 + 模板）。

## 核心能力
- **文案风控**：内置 `scripts/qc.py`（17 项定量 + 平台风控 + 固定签名自动质检）。
- **豆包 Seed-TTS 2.0 配音**：`scripts/vo_doubao.py` 默认锁定渊博小叔 2.0 提速版（`speech_rate=25` + `atempo=1.08` + `-15 LUFS` + 字级时间戳）。
- **BGM 与微音效**：`scripts/audio_master.py` 生成 A 小调低频氛围垫底 + `whoosh` / `ding` / `click` 三种微音效。
- **防重样视觉体系**：`references/component-library.md` 内置 15 套组件、5 套视觉主题轮换、3–5 秒动效节拍铁律，以及 `3:4（1080×1440）` 与 `9:16（1080×1920）` 精确上下左右安全区规范。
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
在 [`panghu-huafang/`](./panghu-huafang/) 目录下提供与「半只肥猫」**100% 彻底隔离**的全新账号生产管线，适用于同平台双号矩阵运营：
- **视觉形态**：**一镜到底无限画布（手绘思维导图）**——暖米点阵素描纸大画布 + 虚拟摄像机沿手绘弧线箭头平滑平移推拉 + 结尾全景拉远，彻底告别切页 PPT 卡片。
- **女声配音**：`panghu-huafang/scripts/vo_panghu.py` 锁定豆包 Seed-TTS 2.0 **小何 2.0** 真人口语女声（`zh_female_xiaohe_uranus_bigtts`，`speech_rate=3`）。
- **合规与防串台校验**：`panghu-huafang/scripts/qc_panghu.py` 严守 L1 合规红线，并自动拦截一切 A 号口头禅；锁定干脆收口「这里是胖虎的花房，下期见。」。
