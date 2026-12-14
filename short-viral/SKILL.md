---
name: 产业快拆爆款视频
description: 一站式生成 45–65 秒强钩子、高完播的财经/科技「产业快拆爆款」短视频（默认 3:4 1080×1440，支持 9:16 抖音与 16:9 横屏新闻）。共享 _video-core 工业级流水线与「七大静态预置视觉引擎」（S1 news-blackgold / S2 factory-3d / S3 editorial-collage / S4 physics-sandbox / S5 exploded-hardware / S6 geo-tactical-map / S7 boardgame-diorama），4 幕模块化小文件（每幕 ≤220 行永不断流）+ vo_batch.py 提速配音自动字幕 + scaffold_video.py 一键脚手架 + mix_sfx.py 整轨拟音真空静音 + verify_ship.py 全自动质检渲染。触发词：产业快拆爆款视频、产业快拆、短版产业视频、做个短版爆款、60秒产业快拆、3D微缩工厂风、桌面拼贴风、物理沙盒风、硬件爆炸解剖风、3D地图航线风、微缩桌游棋盘风、日更风格轮换。
---

# 产业快拆爆款视频 · 45–65 秒公域拉新流水线

> 开工先读[视频制作负面清单](../_video-core/docs/VIDEO-REDLINES.md)。禁止图片位移冒充视频、PPT 套版及跨片复用同一模板。分镜对比往期，按本期问题重做构图和动作。正式输出须通过源码、成片画面检查并由制作者完整看听。旧示例的固定节拍和排版与本清单冲突时，以清单为准。

> **【全局第一位最高红线 · 100% 强制生效 · 一票否决】严禁使用静态图片/位图位移（缓慢放大/平移）来冒充视频！**
> 绝不允许用一张静态位图缓慢缩放/平移充当视频画面。每一幕必须用程序化动效、动态硬件剖面、实时物理/数据演变与清晰视觉推进驱动，彻底消灭“剪映 5 分钟图片 PPT 质感”！

本技能专攻 **45–65 秒强钩子拉新与日更矩阵**（不限时长、完整还原原文走「产业拆解视频」），与长版共享同一套 `~/.gemini/config/skills/_video-core/` 自动化底座与七大静态引擎——**模型零写胶水、只写 4 个 ≤220 行的高频分幕文件，快稳不卡死。**

## 一、短版爆款锁定参数

| 项 | 锁定值 | 说明 |
|---|---|---|
| **目标时长/字数** | **参考 `45–65s`（`200–280 字`，不硬卡时长）** | 仅在主动「只挖一站」做快拆时走本技能；需要完整还原原文则直接走「产业拆解视频」（不限时长） |
| **画幅** | 默认 **`3:4`（`1080×1440`, 30fps）** | 支持 `9:16`（抖音右 148 / 底 440）与 `16:9`（横屏） |
| **配音与响度** | 豆包 2.0 渊博小叔 **`rate=9`（~250字/分）** · **`-15.0 LUFS`** | 干脆利落又给硬核理解留呼吸；反转前自动切 `0.22–0.25s` BGM 真空静音 |
| **七大视觉引擎** | `news-blackgold` / `factory-3d` / `editorial-collage` / `physics-sandbox` / `exploded-hardware` / `geo-tactical-map` / `boardgame-diorama` | **开工仅读 1 份速查表**：`~/.gemini/config/skills/_video-core/docs/INDUSTRY-ENGINES-API.md`；同一天发 3–4 条严禁撞风 |
| **封面与品牌** | `0.00–0.55s` 内置公司名封面 · 尾帧 `0.5s` 干脆结束 | 仅署 **`逻辑黑箱`**（已与「半只肥猫」解绑）；严禁 `半只肥猫 / 胖虎的花房 / 快拆 / 产业快拆 / 60S / 产业拆解` 等串台或废标签 |

---

## 二、短版跟拍口播结构（V5.0 · 2026-12-13 定案：选题不原创，什么火跟什么）

> **开工先读 1 份手册**：`~/.gemini/config/skills/_video-core/docs/SCRIPT-PLAYBOOK.md`（V5.3）。**先读「爆款八条」再写稿**（讲"你"的事、先讲用途再说名字、挖坑必填、1 句〔金句〕、1 处真人表达、不吓唬不夸大、结尾情绪往上、一条走到底的线）。先做【关 0 跟拍卡】：原文存为 `<proj>/source.txt`，若拿到爆款原片 MP4 可用 `hf_toolkit.py measure <ref.mp4> --out <proj>/ref_measure` 量化切镜节奏（只学节奏不抄构图），输出 5 行跟拍卡（原作问题 / 原作切口 / 我的换角度方法 / 新增量 / 时长与还原度）。**尽量还原原文并适度口语化**：文字重复度 ≤60%，原作数据逐条核实。

1. **`【1 钩子】`（0–8s｜30–45 字）**：第一句必须有"你"，3 秒内问出问题 → 替观众说出常识答案 → 翻转 → 一句话交代"今天只看哪一站"。不出现英文缩写和术语。
2. **`【2 第一层】`（8–25s｜70–90 字）**：这一站是什么、为什么重要；用站点四件套（比喻定位 + 数字马上翻译 + 生活化比喻 + 推进问题）。
3. **`【3 拆到底】`（25–45s｜70–90 字）**：再往下一层，全世界只有谁能做 / 差距到底在哪；这是全片信息量最大的一段。
4. **`【4 揭晓与收尾】`（45–60s｜40–55 字）**：用"所以"正面回答开头的问题 + 一句克制、能截图的结论 + 落款 `我是逻辑黑箱。`（**禁止"关注我 / 带你看懂"**）。

> **句子规则（`qc.py --tier short` 自动守门）**：数字 ≤10 个，每个大数字后面紧跟翻译；英文缩写 ≤3 种；全片问号 ≥2 个；比喻 ≥1 处；禁用词（死穴、反派、物理墙、硬核、死死摁住、离谱、癫、炸裂、慢着、关注我……）一律判红。封号级红线不变：买卖建议、目标价、站外导流、承诺收益、煽动句式。

> **标题与封面**：标题 = 一个问题 + 一个人人认识的名字；封面主字 ≤12 字，写成问题或反差，必须有主体名；不放"不作投资建议"这类研报模板元素。封面、标题、首句写三句不同的话。

---

## 三、四关工业流水线

### 关 1 · 跟拍卡 + 短版脚本 + `qc.py --tier short` 0 红放行
- 必跑质检（**0 红**放行；跟拍稿必须带 `--source`）：
  ```bash
  python3 ~/.gemini/config/skills/产业快拆爆款视频/scripts/qc.py <proj>/script.md --tier short --brand heixiang --source <proj>/source.txt
  ```

### 关 2 · 一键提速配音 + 时间轴 + 自动字幕（1 条命令）
```bash
python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
  --profile feimao-short --out <proj> --max-chars 14 --keywords "公司名,核心词1,核心词2"
```
- 一次输出 `seg1..seg4.mp3`、全局对齐的 `assets/audio/timeline.json`（含 4 幕边界）与自动断句高亮的 `assets/captions.js`。

### 关 3 · 一键脚手架 + 写 4 幕高频动效 `act01..act04.js` + 整轨拟音
1. 一键生成工程骨架（自动拷贝静态引擎、BGM、内置封面、薄壳 `stage.html`、字幕层与 `index.html`）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-short --style <style_id> --aspect 3x4 \
     --company "<公司名>" --title "<四字上行|四字下行>" --sub "<反差事实一句>"
   ```
2. 按 `timeline.json` 写出 12–15 行精简节拍表，再分 2 轮（**每轮最多写 2 个文件**）完成 `assets/act01.js`..`act04.js`（**每文件 ≤220 行**）：
   - **2–3 秒高频动效铁律**：每 2–3 秒必有一次视觉推进——**优先硬件爆炸剖面 / 流体 / 通电 / 工艺流动画**（仅出现高反差大数时按需选用滚轮/砸章），动作精确踩在 `words[].start`；
   - 画面极简少字（单标签 3–6 字），严禁复述口播。
3. 写 `assets/audio/events.json` 并一键合成整轨 `sfx.wav` + 切出 `0.25s` BGM 真空静音（完成后重跑 `scaffold_video.py` 自动挂载音频，已有 `act*.js` 自动保留不覆盖）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/mix_sfx.py \
     --duration <总时长> --events <proj>/assets/audio/events.json --out <proj>/assets/audio/sfx.wav \
     --bgm-in <proj>/assets/bgm/<bgm>.mp3 --bgm-out <proj>/assets/audio/bgm_ducked.mp3 \
     --vacuums "<反转秒数>"
   ```

### 关 4 · 一键守门 + 最严厉反对者红队质检 + 渲染母带 + 交付
1. 守门 + 抽帧拼图/元素清单 + 洋葱皮轨迹图（`scaffold_video.py` 已自动注入 `bgm_beats.js`，分幕可调用 `VFX.nearestBeat` / `VFX.beatPulse` 踩点）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-short --snapshot --keyframes
   ```
   用 `read_file` 审看 `<proj>/snapshots/contact-sheet.jpg` 与 `keyframes-ghost.png` 并核查 `assets/captions.js`（渲染自动启用 M4 实测最优 `--workers 3`）。
2. **强制红队自检（遵循全局规则 `video-adversarial-qc.md`，未过严禁交付）**：扮演「最严厉的反对者」，逐项排查①画面是否单调/PPT化/有传播钩子；②画面/文字/字幕/内容是否有错漏、重叠、劈字或小字；③偏素枯燥即刻自行优化并复验抽帧；④确认达到一条合格好视频标准后再渲染交付。
3. 渲染 30fps MP4 + 自动响度母带 + 导出第 0 帧 `cover.png`（**一次只渲一条**）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-short \
     --render <proj>/output-short-3x4.mp4 --auto-master
   ```
4. 交付：成片链接 + 独立 `cover.png` + **单行「标题 + 5 个标签」**（严禁 `#A股 / #财经 / #研报 / #财报 / #投资`）+ 简明红队自检与返工记录。

---

## 四、稳定出片硬护栏（全局强制）
1. **单文件 ≤220 行、单轮最多写 2 个文件**：严禁把整片写回单文件 `index.html`，杜绝长输出断流。
2. **日更 3–4 条隔离执行**：同日连产多条不同风格时，逐条用独立子任务/会话隔离上下文，渲染严格串行。
