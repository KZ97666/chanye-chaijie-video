# finance-dark-video

暗色黑金机构研报风财经/科技产业短视频全自动生产管线（Skill + 脚本 + 模板）。

## 核心能力
- **文案风控**：内置 `scripts/qc.py`（17 项定量 + 平台风控 + 固定签名自动质检）。
- **豆包 Seed-TTS 2.0 配音**：`scripts/vo_doubao.py` 默认锁定渊博小叔 2.0 提速版（`speech_rate=25` + `atempo=1.08` + `-15 LUFS` + 字级时间戳）。
- **BGM 与微音效**：`scripts/audio_master.py` 生成 A 小调低频氛围垫底 + `whoosh` / `ding` / `click` 三种微音效。
- **防重样视觉体系**：`references/component-library.md` 内置 15 套暗色黑金组件、3–5 秒动效节拍铁律，以及 `3:4（1080×1440）` 与 `9:16（1080×1920）` 精确上下左右安全区规范。
- **样板构建器**：`templates/build_v2_dark.py` 为 HyperFrames 3:4 暗色机构研报终端参考实现。

## 本地凭证配置（不入库）
将豆包语音大模型 API Key 写入 `~/.config/vo/doubao.env`（`chmod 600`）：
```bash
DOUBAO_API_KEY=你的API_Key
```
