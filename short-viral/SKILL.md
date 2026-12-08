---
name: 产业快拆爆款视频
description: 一站式生成 45–65 秒强钩子、高完播的财经/科技「产业快拆爆款」短视频（默认 3:4 1080×1440，支持 9:16 抖音与 16:9 横屏新闻）。共享 _video-core 工业级流水线与「七大静态预置视觉引擎」（S1 news-blackgold / S2 factory-3d / S3 editorial-collage / S4 physics-sandbox / S5 exploded-hardware / S6 geo-tactical-map / S7 boardgame-diorama），4 幕模块化小文件（每幕 ≤220 行永不断流）+ vo_batch.py 提速配音自动字幕 + scaffold_video.py 一键脚手架 + mix_sfx.py 整轨拟音真空静音 + verify_ship.py 全自动质检渲染。触发词：产业快拆爆款视频、产业快拆、短版产业视频、做个短版爆款、60秒产业快拆、3D微缩工厂风、桌面拼贴风、物理沙盒风、硬件爆炸解剖风、3D地图航线风、微缩桌游棋盘风、日更风格轮换。
---

# 产业快拆爆款视频 · 45–65 秒公域拉新流水线

本技能专攻 **45–65 秒强钩子拉新与日更矩阵**（3–4 分钟长片走「产业拆解视频」），与长版共享同一套 `~/.gemini/config/skills/_video-core/` 自动化底座与七大静态引擎——**模型零写胶水、只写 4 个 ≤220 行的高频分幕文件，快稳不卡死。**

## 一、短版爆款锁定参数

| 项 | 锁定值 | 说明 |
|---|---|---|
| **目标时长/字数** | **`45–55 秒`（严格 ≤60s）｜`180–230 字`** | 只打穿 **1 个最锋利反常识切口**，严禁塞支线信息 |
| **画幅** | 默认 **`3:4`（`1080×1440`, 30fps）** | 支持 `9:16`（抖音右 148 / 底 440）与 `16:9`（横屏） |
| **配音与响度** | 豆包 2.0 渊博小叔提速版 `rate=12` · **`-15.0 LUFS`** | ~275 字/分紧凑新闻感；反转前自动切 `0.22–0.25s` BGM 真空静音 |
| **七大视觉引擎** | `news-blackgold` / `factory-3d` / `editorial-collage` / `physics-sandbox` / `exploded-hardware` / `geo-tactical-map` / `boardgame-diorama` | **开工仅读 1 份速查表**：`~/.gemini/config/skills/_video-core/docs/INDUSTRY-ENGINES-API.md`；同一天发 3–4 条严禁撞风 |
| **封面与品牌** | `0.00–0.55s` 内置公司名封面 · 尾帧 `0.5s` 干脆结束 | 右上 **`半只肥猫`** / 左下 **`逻辑黑箱`**；严禁 `快拆 / 产业快拆 / 60S / 产业拆解` 等废标签 |

---

## 二、四拍科技爆款结构（科技为主 · 财务为辅 · 保持 `1/2/3/5` 段号兼容 `qc.py V4.0`）

> **数字总阀与转译铁律（`qc.py --tier short` 自动守门）**：
> - **全片数字总量 `2–5 个`**（严禁堆砌参数念说明书），其中**工程/物理数字 `≥2 个`**（℃、kW、nm、μm、GHz、毫秒、良率、颗、层等），**财务/商业数字 `≤1 个`（目标 0–1 个，且价值量/份额/订单/单价均计入财务轨）**。
> - **三条财务转科技心法**：① 金额 → 换成工程代价或单机物理增量；② 研发费用 → 换成精度/良率试错门槛；③ 财报结果 → 只留段 5 一句商业盖章。

1. **`【1 物理钩子】`（0–6s｜25–35 字）**：`[具体硬件/工序]` + `[反常识物理极限或视觉冲突]`（≤18 字、2.5s 说完）。**红线：0 财务数字**，严禁财报体与谜语人。
2. **`【2 技术死穴】`（6–20s｜55–70 字）**：直给真正的物理敌人（卡在热、光、电、材料还是微米级精度），配 **1 个生活化实物类比**，多用物理动作词（刻、镀、焊、冷却、衰减、封装等）。
3. **`【3 硬核破局】`（20–36s｜50–65 字）**：讲清这家公司改了哪道工序、换了什么结构或材料、如何跨过物理墙；只留 **1–2 个高体感工程参数**，画面主推**动态硬件解剖 / 工艺流动画**（不强塞数字滚轮）。
4. **`【5 商业盖章】`（36–52s｜40–55 字）**：**只用 1 句**带出商业意义（最多 1 个订单/份额/成本数字，证明不是实验室 PPT）+ 1 句锋利产业技术判断 + **短版极简落款**（`我是半只肥猫，下期拆XXX。`），严禁假互动问句。

---

## 三、四关工业流水线

### 关 1 · 短版脚本 + `qc.py --tier short` 0 红放行
- 严守全部 L1 合规红线（点名上市公司 ≤2 家、盈利/估值口径 ≤1 次、零证券指向/预测/导流/承诺/涉外对抗词）。
- 必跑质检（**0 红**放行）：
  ```bash
  python3 ~/.gemini/config/skills/产业快拆爆款视频/scripts/qc.py <proj>/script.md --tier short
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
1. 守门 + 抽帧拼图：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-short --snapshot
   ```
   用 `read_file` 审看 `<proj>/snapshots/contact-sheet.jpg` 并核查 `assets/captions.js`。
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
