---
name: 半只肥猫3D视频
description: 专供独立账号「半只肥猫」的 16:9 横屏电影级 Three.js 真 3D 硬核科技视频流水线（与「逻辑黑箱」「胖虎的花房」在画幅、3D 渲染栈、声纹、BGM、署名上 100% 彻底隔离）。基于 _video-core + 本地 Three.js r147 PBR 物理渲染（金属/铜/硅片/玻璃材质、影棚环境光、实时阴影、相机推轨俯冲穿越）+ 2D 精密工程 HUD 叠层 + 首批 3 套真 3D 引擎（hardware-3d-pro / factory-3d-pro / micro-physics-3d）+ 豆包 2.0 真人播客男声主选 H1 刘飞 2.0（内置备选 H3 大壹 2.0 一键热切换）+ 原生语速零 AI 味棚录 EQ + 3 首全新电影级氛围 BGM（04-ambiment / 05-industrial-cinematic / 06-perspectives）+ 3D 空间拟音。触发词：半只肥猫3D视频、半只肥猫视频、用半只肥猫做、16:9 3D视频、Three.js视频、3D硬件爆炸Pro、3D洁净室工厂Pro、微观物理3D。
---

# 半只肥猫 · 16:9 电影级真 3D 硬核科技视频流水线

本技能专供独立旗舰账号 **「半只肥猫」**，定位 **16:9 横屏电影级 3D 深度科技/物理拆解**，与「逻辑黑箱（竖屏 2D/2.5D 产业拆解）」「胖虎的花房（竖屏手绘趣味商业）」**100% 彻底隔离**。

## 一、独立隔离参数（与前两号零复用）

| 项 | 半只肥猫 3D 锁定值 | 隔离与热切换说明 |
|---|---|---|
| **默认画幅** | **`16:9`（`1920×1080`, 30fps）** | 面向 B 站 / 视频号横版 / 公众号长文内嵌；字幕单行 `≤18 字` |
| **渲染引擎** | **Three.js r147 WebGL PBR 真 3D（v3.0 暗黑/明调 C4D 双影棚）+ 2D 极简工程 HUD** | 盒式 UV 零拉伸 CNC 倒角 + 菲涅尔增透光学玻璃 Shader + GLSL 热成像 + 悬浮微粒 + 双点泛光/变形宽银幕眩光 + 16:9 无框电影字幕；Apple Metal GPU 硬件渲染 |
| **视觉引擎库** | `hardware-3d-pro`（M1 v2.0 暗黑 CNC 硬件）/ `factory-3d-pro`（M2 v2.0 明调 C4D 工业橙工厂）/ `micro-physics-3d`（M3 微观物理场） | 速查表：`~/.gemini/config/skills/_video-core/docs/FEIMAO-3D-ENGINES-API.md`；2–4 分钟长片支持在 `engine.js` 构建 3–5 个独立 3D 世界按幕切换防疲劳 |
| **默认主声纹（H1）** | **刘飞 2.0** `zh_male_liufei_uranus_bigtts`（`--profile feimao-3d` · **`rate=0`** · `-15.0 LUFS`） | 播客级真人男声，年轻克制、换气与连读极自然、零 AI 味；自动叠加棚录电容麦 EQ（`175Hz +1.6dB` / `9.5kHz -1.8dB`） |
| **已登记备选声纹（H3）** | **大壹 2.0** `zh_male_dayi_uranus_bigtts`（`--profile feimao-3d-h3` · **`rate=0`**） | **随时热切换记录**：只要用户说「换一下声音 / 换 H3」，直接把 `--profile feimao-3d` 改为 `--profile feimao-3d-h3`（或修改 `vo_batch.py` 默认项）即可无缝切到成熟厚重播客感 |
| **专属 BGM 曲库** | 默认 `04-ambiment.mp3`（通透钢琴氛围，`vol=0.22`） / `06-perspectives.mp3`（M2 工厂）/ `05-industrial-cinematic.mp3`（暗黑危机题材） | 100% 独立于旧 3 首 BGM；混音必加 `--vocal-carve`（自动先归一化至 `-14 LUFS` 再于 2.4kHz 轻切 `-2.5dB`，稳在人声下 `12dB` 清晰耐听）+ 高潮前 `0.25s` 真空静音 |
| **专属 3D 空间拟音** | `servo_whir` / `metal_latch` / `sub_drop` / `laser_pulse` / `deep_whoosh` | 伺服电机、金属锁扣、深低音落地、激光/微流脉冲、相机俯冲气浪 |
| **品牌与防串台** | 仅署 **`半只肥猫`** · 专属结尾：**`这里是半只肥猫，下期接着拆。`**（或 `这里是半只肥猫，带你把技术拆到底层。`） | 严禁出现 `逻辑黑箱`、`胖虎的花房`、`产业快拆`、`60S` 等任何串台或废标签 |

> **零 AI 味写稿与配音铁律**：① **稿子写给嘴巴说**（短句、口语连接词、自然断气，严禁书面公文长句）；② **锁死原生语速 `rate=0`**（不拉高加速防电子压缩感）；③ 播客自然聊天气口提示词 + 电容麦 EQ + BGM `--vocal-carve`。

---

## 二、四关工业流水线

### 关 1 · 深度物理剧本与合规校验
- 聚焦 **物理反派 + 工程取舍（Trade-off）+ 硬件/微观可视化结构**，严守「科技深度为主 · 财务为辅」红线（段 1 严格 0 财务数字、全片零荐股/零股价/零涉外对抗词）。
- 第 0 帧内置封面（`0.00–0.60s`）采用**透明左排版海报 + 右侧实景 3D 英雄物体**，0.60s 后封面字淡出、同一 3D 物体原地无缝起动，绝不做廉价素底格子封面。

### 关 2 · 批量配音 + 时间轴 + 16:9 语义字幕
```bash
python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
  --profile feimao-3d --out <proj> --max-chars 18 --keywords "核心词1,核心词2,半只肥猫"
```

### 关 3 · 16:9 Three.js 脚手架 + 分幕 3D 运镜编排 + 空间拟音混音
1. 一键生成 Three.js 工程（自动拷贝 `three.min.js`、`core.js`、`core3d.js`、对应 3D 引擎、专属电影 BGM、双层 WebGL+HUD `stage.html` 与透明海报 `cover.html`）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-3d --style <hardware-3d-pro|factory-3d-pro|micro-physics-3d> \
     --aspect 16x9 --company "<主题/主体名>" --title "<主标题上行|主标题下行>" --sub "<核心反差物理事实>"
   ```
2. 分轮编写 `assets/act01.js..actNN.js`（**每文件 ≤220 行、单轮最多写 2 个文件**），在 `window.__ACTS_3D` 注册各幕相机运镜、机械爆炸/流体/热效状态与 3D 追踪 HUD 标注，动作精确踩在 `timeline.json` 的 `words[].start` 上。
3. 编写 `assets/audio/events.json` 并合成 3D 空间拟音轨 + 真空静音 BGM（完成后重跑一次 `scaffold_video.py` 自动挂载音频，不覆盖已有 `act*.js`）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/mix_sfx.py \
     --duration <总时长> --events <proj>/assets/audio/events.json --out <proj>/assets/audio/sfx.wav \
     --bgm-in ~/.gemini/config/skills/_video-core/assets/bgm/<bgm>.mp3 \
     --bgm-out <proj>/assets/audio/bgm_ducked.mp3 --vacuums "<高潮秒数1>,<金句秒数2>"
   ```

### 关 4 · 守门 + 红队全分辨率抽帧复核 + 渲染母带
1. 静态守门 + 抽帧（须含封面、高潮爆炸/热墙、Dive-in 特写、结尾）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-3d --snapshot
   ```
   按 `video-adversarial-qc.md` 必查 `contact-sheet.jpg` + 至少 2 张原尺寸 `1920×1080` PNG 单帧，严查 HUD 卡片重叠、InstancedMesh 裁切、发光过曝及字重。
2. 渲染 1920×1080 30fps 母带 MP4 + 自动响度修正 + 导出第 0 帧 `cover.png`：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-3d \
     --render <proj>/output-feimao-3d-16x9.mp4 --auto-master
   ```
3. 交付：成片链接 + 独立 `cover.png` + 单行「标题 + 5 个非财经标签（含 `#半只肥猫`）」+ 简明红队自检与返工记录。
