---
name: 产业拆解视频
description: 一站式生成高质感、强动效的财经/科技产业拆解中短视频（支持 60–90 秒常规版与 3–4 分钟深度长片，默认 3:4 1080×1440，支持 9:16 抖音与 16:9 横屏）。基于 _video-core 工业级流水线与「七大静态预置视觉引擎」（S1 news-blackgold / S2 factory-3d / S3 editorial-collage / S4 physics-sandbox / S5 exploded-hardware / S6 geo-tactical-map / S7 boardgame-diorama），动态多幕架构（短片 4 幕 / 3–4 分钟长片 8–12 幕，单文件硬限 ≤220 行永不断流）+ vo_batch.py 自动分块配音/字幕 + scaffold_video.py 一键脚手架 + mix_sfx.py 整轨拟音与真空静音 + verify_ship.py 全自动质检渲染母带。触发词：产业拆解视频、用产业拆解视频出片、用固定流程出片、做成产业拆解视频、3D微缩工厂风、桌面拼贴风、物理沙盒风、硬件爆炸解剖风、3D地图航线风、微缩桌游棋盘风、日更风格轮换。
---

# 产业拆解视频 · 工业级多幕电影流水线（支持 1–4 分钟长片）

本技能接入共享底座 `~/.gemini/config/skills/_video-core/`，将底层引擎、配音分块、字幕生成、脚手架装配、音效混音与响度母带全部脚本化——**模型只专注剧本与分幕创意动画（每幕 ≤220 行），3–4 分钟长片同样稳如磐石、零断流。**

## 一、默认锁定参数

| 项 | 默认锁定值 | 说明 |
|---|---|---|
| **支持时长** | **90 秒 – 4 分钟深度拆解**（亦可做 60s） | 3–4 分钟长片自动切分 **8–12 幕**（每幕 ~18–24s），避免大文件与长 TTS 超时 |
| **默认画幅** | **`3:4`（`1080×1440`, 30fps）** | 同步支持 `9:16`（抖音避让右 148 / 底 440）与 `16:9`（横屏深度片） |
| **配音与响度** | 豆包 2.0 渊博小叔 **`rate=6`（~235字/分）** · **`-15.0 LUFS`** | 凭证读 `~/.config/vo/doubao.env`，从容有深度；终片实测 `-14.5 ~ -16.5 LUFS`、TP `≤ -1.0 dBTP` |
| **七大视觉引擎** | `news-blackgold` / `factory-3d` / `editorial-collage` / `physics-sandbox` / `exploded-hardware` / `geo-tactical-map` / `boardgame-diorama` | **开工仅需读 1 份精简表**：`~/.gemini/config/skills/_video-core/docs/INDUSTRY-ENGINES-API.md`（禁止再重抄底层引擎源码） |
| **品牌与合规** | 仅署 **`逻辑黑箱`**（已与独立 3D 账号「半只肥猫」彻底解绑） | 严禁出现 `半只肥猫 / 胖虎的花房 / 快拆 / 产业快拆 / 60S / 产业拆解` 等串台或废标签；第 0 帧内置封面（`0.00–0.60s`）必含主体公司名且落中间 `1080×1080` 安全区 |

> 手机端字号底线（最小 `≥28px` / 字幕 `46px` / 极简少字不复述口播）已由全局规则与 `core.js` / `captions.html` 自动锁死。

---

## 二、四关工业流水线（高稳、零胶水手写）

### 关 1 · 五拍科技深度改写 + `qc.py` V4.1 0 红放行
1. 将素材改写为 5 段「科技深度为主 · 财务为辅」口播稿（保持段号 `1/2/3/4/5` 兼容：**`【1 物理钩子】` `【2 技术死穴】` `【3 硬核破局】` `【4 人】` `【5 商业盖章】`**），严守以下铁律与 L1 红线：
   - **数字总阀与听觉减负（`qc.py` V4.1 硬控）**：全片数字总量 **`4–10 个`**，其中**工程/物理数字 `≥4 个`**，**财务/商业数字 `≤2 个`**（价值量、份额、订单、单价均算财务）；专业英文缩写 **`≤4 种`**且首次中文带出；严禁抽象 PPT 腔与廉价震惊体/假互动；
   - **前 6 秒（段 1）**：`[具体硬件/工序]` + `[感知尺度/反常结果]`（≤18 字），**红线：0 财务数字**；**封面定格即首镜画面，0.6s 原地起动**；封面（公司+冲突）/ 标题（悬念）/ 首句（画面）三级接力绝不重复；
   - **深度穿透三板斧（段 2–4）**：① **物理反派 + 工程取舍 Trade-off**（必须讲清为什么旧路线/B 方案走不通，避免浅层科普）；② **感知尺度翻译**（晦涩参数译成头发丝/电磁炉/做 10 扔 8 等身体可感知画面）；③ **缩放镜头 + 中段开环**（宏观→设备→微观工序→产线与人→拉回宏观，每 10–20s 埋并兑现 1 个内容悬念；画不出来的抽象句一律改写）；
   - **合规底线**：同一视频点名上市公司 **≤2 家**；盈利/估值口径 **≤1 次**；零证券指向硬档词、零预测句式、零站外导流、零承诺性表述、零涉外对抗词；
   - **锋利收口（段 5）**：1 句商业盖章 + **1 句冷静、有立场、可截屏转发的产业认知金句**（落点在东西/工序/物理瓶颈）+ 下期内容钩 + **长版固定签名一字不改**（`这里是逻辑黑箱，关注我，带你看懂产业里那些不声不响的卡点。`），说完 `0.5s` 干脆结束。
2. 必跑质检（**0 红**才放行）：
   ```bash
   python3 ~/.gemini/config/skills/产业拆解视频/scripts/qc.py <proj>/script.md --tier long
   ```

### 关 2 · 一键批量配音 + 长片自动分块 + 自动字幕（1 条命令）
```bash
python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
  --profile feimao-full --out <proj> --max-chars 14 --keywords "公司名,核心词1,核心词2"
```
- 自动完成：拆段 → 英文缩写防误读 → 长段超 210 字自动按句分块调用豆包（45s 超时 + 3 次重试 + 缓存复用）→ 拼合 `-15 LUFS` → 输出含全局时间戳与 `suggested_acts`（3–4 分钟自动划 8–12 幕）的 `assets/audio/timeline.json` → 自动生成 `assets/captions.js`（**零手写字幕**）。

### 关 3 · 一键脚手架 + 只写分幕创意 `act01.js..actNN.js` + 整轨拟音
1. 按题材选定风格（同一天连发不撞风；硬件→`exploded-hardware`、版图→`geo-tactical-map`、洗牌→`physics-sandbox`、商战→`boardgame-diorama`、公告→`editorial-collage`、产线→`factory-3d`、快讯硬账→`news-blackgold`），一键生成工程骨架：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-full --style <style_id> --aspect 3x4 \
     --company "<公司名>" --title "<四字上行|四字下行>" --sub "<反差事实一句>"
   ```
   - 自动拷贝静态 `core.js`、`engine.js`、`gsap.min.js`、`bgm`，并生成 28 行 `stage.html`、62 行 `captions.html`、内置封面 `cover.html`、`index.html` 与全部 `assets/act01.js..actNN.js` 桩文件。
2. 输出 **15 行精简节拍清单**（时间段｜关键词｜画面动作｜SFX；用户要求直接出片则自查后直接开工），再逐批编写 `assets/act01.js`..`actNN.js`：
   - 善用 `VFX.style.*` 与 `VFX.drawOdometer` / `drawStampSlam` / `drawWarmArchiveCard` / `drawHalfCatBadge`；
   - **每 3–5 秒必有明确动效变化**，核心数字与砸章精确踩在 `timeline.json` 的 `words[].start` 上；
   - 画面极简少字（单标签 3–6 字），严禁复述口播或写 `注：...`。
3. 写 `assets/audio/events.json`，一键合成整轨 `sfx.wav` 并自动在反转/金句前切出 `0.25s` BGM 真空静音（再重跑一次 `scaffold_video.py` 自动挂载 `sfx.wav` 与 `bgm_ducked.mp3`，加不覆写 act 默认保护）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/mix_sfx.py \
     --duration <总时长> --events <proj>/assets/audio/events.json --out <proj>/assets/audio/sfx.wav \
     --bgm-in <proj>/assets/bgm/<bgm>.mp3 --bgm-out <proj>/assets/audio/bgm_ducked.mp3 \
     --vacuums "<反转秒数1>,<封顶秒数2>"
   ```

### 关 4 · 一键守门 + 最严厉反对者红队质检 + 渲染母带 + 交付
1. 静态护栏 + 抽帧拼图（一次最多 10 帧覆盖封面与各幕中点）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-full --snapshot
   ```
   用 `read_file` 按手机缩略图视角审看 `<proj>/snapshots/contact-sheet.jpg` 并核查 `assets/captions.js`。
2. **强制红队自检（遵循全局规则 `video-adversarial-qc.md`，未过严禁交付）**：扮演「最严厉的反对者 / 毒舌总编」，一票否决核查四项——①画面是否单调/PPT化/缺具象动态视觉隐喻与传播力；②画面/文字/字幕/内容是否有错漏、重叠、劈字或标点残渣；③凡判定偏素或枯燥，必须先自行升级画面与封面并复验抽帧；④是否达到一条合格好视频的标准。
3. 顺序渲染 30fps MP4（**一次只渲一条**）+ 自动母带响度修正 + 导出第 0 帧 `cover.png`：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-full \
     --render <proj>/output-3x4.mp4 --auto-master
   ```
   （常规日更以 `contact-sheet.jpg` + 反对者自检全过 + `verify_ship.py` 时长/响度全绿即交付；新风格首跑或异常时再 `read_file` 抽看 MP4。）
4. 交付物：成片链接 + 独立 `cover.png` + **单行「标题 + 5 个标签」**（紧跟标题后，共 5 个，严禁出现 `#A股 / #财经 / #研报 / #财报 / #投资`）+ 简明红队自检与返工记录。

---

## 三、稳定出片硬护栏（防卡死 / 防断流，全局强制）
1. **单文件 ≤220 行、单轮最多写 2 个 `actXX.js`**：严禁把整片塞进单个大 HTML，3–4 分钟长片必须拆成 8–12 个小幕分轮落盘。
2. **禁止读取大体积旧源码**：常规出片只需看 `_video-core/docs/INDUSTRY-ENGINES-API.md`，不读冗余旧文档。
3. **多条视频隔离执行**：若同一次指令需产多条视频或叠加长公众号，务必用独立子任务/独立会话逐条隔离执行，且渲染严格串行。
