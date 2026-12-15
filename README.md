# 产业拆解视频 · 工业级多风格短视频生产管线

先读[禁做项与定稿保护规则](_video-core/docs/VIDEO-REDLINES.md)，按[制作单](examples/heixiang/bef/brief.md)先写禁做项，再锁定保留项，最后列出允许改动的范围。新片独立设计，同片按时码修订。

面向「半只肥猫 / 逻辑黑箱」（长版 1–4 分钟产业拆解 + 45–65 秒快拆爆款）与「胖虎的花房」（100% 彻底隔离的趣味财经与手绘矩阵）的一站式自动化视频生产底座（Skill + 静态视觉引擎库 + 批产脚本）。

## 逻辑黑箱 · B＋E＋F 人物 IP

[导演决策、冲突复盘与免费 Blender 试镜](references/heixiang/DIRECTING.md) · [全流程与调用命令](references/heixiang/BEF.md) · [出镜表示例](examples/heixiang/bef/ai.json) · [素材目录](examples/heixiang/bef/catalog.json) · [封面尺寸工具](examples/heixiang/bef/cover.html)

同片等时局部改画面先用 `bef.py lock` 指定认可版与允许帧区间，剪后用 `compare`。检查全片不扩大修改范围。新片先试一镜，默认关闭付费配音。下文通用账号的画幅、音色和风格预设不适用于逻辑黑箱。

逻辑黑箱深度片使用 `heixiang-bef`。写实封面、场景人物和手办互动随内容安排。支持 4∶3、24 fps、刘飞配音和首帧半秒封面。克隆后可直接读取[随仓人物与动效素材](assets/heixiang/bef/README.md)，含静态形象、4 条净画面、74 个面部关键帧和带底图的封面工作台。

```bash
python3 scripts/bef.py list
python3 scripts/bef.py check
python3 scripts/bef.py init "$HOME/Movies/逻辑黑箱/项目/本期"
```

---

## 一、共享工业级流水线底座（`_video-core/` · 2026-12-08 升级）

将底层视觉引擎、配音分块、字幕生成、脚手架装配、音效混音与响度母带全部脚本化，**单文件硬限 ≤220 行、支持 45 秒短片与 3–4 分钟长片（自动划 8–12 幕）永不卡死断流**：

- **4 个自动化流水线脚本（[`_video-core/scripts/`](./_video-core/scripts/)）**：
  - `vo_batch.py`：一键批量调用豆包 Seed-TTS 2.0（长段 >210 字自动按句分块合成、45s 超时 + 3 次重试 + Hash 缓存复用），自动输出含全局时间戳与智能分幕建议的 `timeline.json` 以及自动语义断句的 `assets/captions.js`。
  - `scaffold_video.py`：一键拷贝静态 `core.js`、`engine.js`、`gsap.min.js`、BGM，生成极薄 23 行 `stage.html`、41 行二分查找字幕层 `captions.html`、第 0 帧内置公司名封面 `cover.html`、`index.html` 与全部 `assets/act01.js..actNN.js` 桩文件（通吃 `3:4` / `9:16` / `16:9`）。
  - `mix_sfx.py`：内置 24 种电影级 + 趣味/RPG 拟音，一次合成整轨 `sfx.wav`，并支持自动循环/裁剪 BGM 且在核心反转前精准切出 `0.25s` 真空静音。
  - `verify_ship.py`：一键守门（拦截 >260 行大文件 / `Math.random` / 废标签 / 胖虎串台词）+ `hyperframes check` + `--snapshot` 自动抽帧拼图 + `--render --auto-master` 渲染 30fps MP4、自动压 `-15 LUFS` 母带并导出第 0 帧 `cover.png`。
- **15 套静态预置 Canvas 2D 引擎 + 通用多幕运行时（[`_video-core/engines/`](./_video-core/engines/)）**：
  - **7 套产业视频引擎（[`INDUSTRY-ENGINES-API.md`](./_video-core/docs/INDUSTRY-ENGINES-API.md)）**：`news-blackgold`（黑金新闻）/ `factory-3d`（浅色 3D 微缩工厂）/ `editorial-collage`（Vox 纪实桌面拼贴）/ `physics-sandbox`（物理机关弹珠沙盒）/ `exploded-hardware`（Apple 级 3D 硬件爆炸解剖）/ `geo-tactical-map`（电影级 3D 地图与航线推演）/ `boardgame-diorama`（微缩桌游黏土棋盘）。
  - **8 套胖虎全代码引擎（[`PANGHU-ENGINES-API.md`](./_video-core/docs/PANGHU-ENGINES-API.md)）**：`comic-history` / `rubber-hose` / `pixel-rpg` / `isometric-picture-book` / `ipad-sketch` / `stick-explainer` / `marker-paper` / `sketchnote`。

---

## 二、三大 Skill 入口

1. **通用产业拆解旧版（[参数](references/legacy-industry.md)，逻辑黑箱除外）**：90 秒 – 4 分钟深度拆解（默认 `3:4`，支持 `9:16` / `16:9`），长片自动切分 8–12 幕，锁定豆包 2.0 渊博小叔 `rate=8`，配 `scripts/qc.py` 17 项合规风控质检。
2. **产业快拆爆款视频（[`short-viral/`](./short-viral/)）**：45–65 秒公域拉新与日更矩阵（4 幕高频动效、渊博小叔提速 `rate=12`、`qc.py --tier short`），一天连发 3–4 条乃至一周 7 天零撞风。
3. **胖虎的花房（[`panghu-huafang/`](./panghu-huafang/)）**：100% 隔离主号的趣味财经与手绘管线（默认 `9:16` / 横屏 `16:9` 通吃），锁定豆包 2.0 小何女声 `rate=3` + `03-inspired.mp3` + `qc_panghu.py`（含 `ai_declare` 合规声明、防串台与真人感检查）+ 干脆收口「这里是胖虎的花房，下期见。」。

---

## 三、本地凭证配置（不入库）
将豆包语音大模型 API Key 写入 `~/.config/vo/doubao.env`（`chmod 600`）：
```bash
DOUBAO_API_KEY=你的API_Key
```
