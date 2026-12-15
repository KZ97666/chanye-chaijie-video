---
name: 产业拆解视频
description: 一站式生成高质感、强动效的财经/科技产业拆解视频（不限时长，按原文体量自然展开，默认 3:4 1080×1440，支持 9:16 抖音与 16:9 横屏）。基于 _video-core 工业级流水线与「七大静态预置视觉引擎」（S1 news-blackgold / S2 factory-3d / S3 editorial-collage / S4 physics-sandbox / S5 exploded-hardware / S6 geo-tactical-map / S7 boardgame-diorama），动态多幕架构（按总时长自动切分多幕，单文件硬限 ≤220 行永不断流）+ vo_batch.py 自动分块配音/字幕 + scaffold_video.py 一键脚手架 + mix_sfx.py 整轨拟音与真空静音 + verify_ship.py 全自动质检渲染母带。逻辑黑箱 B＋E＋F、人物 IP、按逻辑黑箱出片优先使用 heixiang-bef。触发词：产业拆解视频、用产业拆解视频出片、用固定流程出片、做成产业拆解视频、3D微缩工厂风、桌面拼贴风、物理沙盒风、硬件爆炸解剖风、3D地图航线风、微缩桌游棋盘风、日更风格轮换。
---

# 产业拆解视频 · 工业级多幕电影流水线（不限时长）

## 开工第一步 · 先排除禁做项

写稿、选材、生成画面或修改工程前，先读[视频制作负面清单](_video-core/docs/VIDEO-REDLINES.md)。每次续做沿用同一份限制。只讨论方案或估算用量时，不启动制作。

1. **禁止**用图片位移、缩放或装饰光效冒充主体动作，禁止 PPT 套版、跨片照搬模板、假口播。禁止为了消除重复而删掉事实所需的限定。
2. **保护定稿**。同片修改先找用户认可的版本，锁定未要求改动的排版、构图、节奏、文案、音轨及封面。全片检查不等于全片重排。
3. **限定执行范围**。先记录本次禁做项、保留项、允许改动的时码与理由，再执行制作要求。新片独立设计。逻辑黑箱以已定稿的《海外 AI》为审美参考，禁止复刻其版式和时间表。
4. **先小范围复核**。先检查最容易出问题的镜头及前后衔接，再批量制作。自查无需用户逐项确认。交付前比对保留项，完整看听并如实记录未验项。

下文的旧示例、预设和自动流程均须遵守以上限制。

## 逻辑黑箱深度片优先入口

用户指定逻辑黑箱、沿用 B＋E＋F 或调用人物 IP 时，先读[制作手册](references/heixiang/BEF.md)，执行 `python3 scripts/bef.py list` 和 `python3 scripts/bef.py check`。新片用 `heixiang-bef`，1920×1440、24 fps、首帧覆盖半秒、刘飞 3.0。改画面保留原声。优先复用已有本机素材，未安装本机库时自动调用 assets/heixiang/bef 随仓素材，不要求每日录制，不自动消费付费服务。按旁白定镜，成片完整复核。该分支以制作手册为准，下面的旧版默认参数仅供其他流程使用。

本技能接入共享底座 `~/.gemini/config/skills/_video-core/`，将底层引擎、配音分块、字幕生成、脚手架装配、音效混音与响度母带全部脚本化——**模型只专注剧本与分幕创意动画（每幕 ≤220 行），任意时长均稳如磐石、零断流。**

## 一、其他新片的默认参数（不覆盖逻辑黑箱 B＋E＋F 或同片定稿）

| 项 | 默认锁定值 | 说明 |
|---|---|---|
| **支持时长** | **不限时长（按原文体量自然展开）** | 短片 4 幕，长片自动按 ~18–24s 切分多幕，避免大文件与长 TTS 超时 |
| **默认画幅** | **`3:4`（`1080×1440`, 30fps）** | 同步支持 `9:16`（抖音避让右 148 / 底 440）与 `16:9`（横屏深度片） |
| **配音与响度** | 豆包 2.0 渊博小叔 **`rate=6`（~235字/分）** · **`-15.0 LUFS`** | 凭证读 `~/.config/vo/doubao.env`，从容有深度；终片实测 `-14.5 ~ -16.5 LUFS`、TP `≤ -1.0 dBTP` |
| **七大视觉引擎** | `news-blackgold` / `factory-3d` / `editorial-collage` / `physics-sandbox` / `exploded-hardware` / `geo-tactical-map` / `boardgame-diorama` | **选用引擎后查阅精简表**：`~/.gemini/config/skills/_video-core/docs/INDUSTRY-ENGINES-API.md`（禁止再重抄底层引擎源码） |
| **品牌与合规** | 仅署 **`逻辑黑箱`**（已与独立 3D 账号「半只肥猫」彻底解绑） | 严禁出现 `半只肥猫 / 胖虎的花房 / 快拆 / 产业快拆 / 60S / 产业拆解` 等串台或废标签；第 0 帧内置封面（`0.00–0.60s`）必含主体公司名且落中间 `1080×1080` 安全区 |

> 手机端字号底线（最小 `≥28px` / 字幕 `46px` / 极简少字不复述口播）已由全局规则与 `core.js` / `captions.html` 自动锁死。

---

## 二、四关工业流水线（高稳、零胶水手写）

同片修改仅执行本次需要的环节，跳过无关的重写、重新配音和全片设计。

### 关 0 · 跟拍卡（选题不原创，什么火跟什么 · 2026-12-13 定案）
- **通过开工检查后，新写稿件再读手册**：`~/.gemini/config/skills/_video-core/docs/SCRIPT-PLAYBOOK.md`（V5.3 爆款口播手册）。**先读「爆款八条」再写稿**：讲"你"的事、先讲用途再说名字、挖坑必填、1–2 句〔金句〕、真人表达、不吓唬不夸大、结尾情绪往上、一条走到底的线；写完做饭桌测试和念出来测试。
- 用户给爆款链接、口播原文或截图 → 原文存为 `<proj>/source.txt` → 输出 5 行跟拍卡（原作问题 / 原作切口 / 我的换角度方法 / 新增量 / 时长与还原度）。若拿到对标爆款 MP4，先跑 `python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py measure <ref.mp4> --out <proj>/ref_measure` 量化原片切镜频率与单镜时长（**只学节奏，严禁照搬构图**）。用户要求直接出片时，自查后直接开工。
- **尽量还原原文，适度口语化改写**：完整保留原作核心事实、数据与主线逻辑，`--source` 测出的 8 字片段重复度 `≤60%`（`≤40%` 最佳）；原作里的数据逐条核实。

### 关 1 · 完整版口播稿（V5.2 跟着走骨架）+ `qc.py` V5.2 0 红放行
1. 按手册写完整版口播稿（**不限时长与字数，尽量还原原文内容**），段号格式 `【数字 名称】`：**`【1 钩子】` → `【2 第一站·XX】` … `【N-1 终点·XX】` → `【N 揭晓与收尾】`**（按原文自然分段，不限段数）：
   - **钩子（0–20s）**：第一句必须有"你"，3 秒内问出问题 → 替观众说出常识答案 → 翻转 → 路线预告（3–5 站 + 1 个反常识彩蛋 + 终点悬念）；第 1 段不出现英文缩写和术语。
   - **每站四件套**：一句比喻定位 + 一个数字（马上翻成倍数或对比）+ 一个生活化比喻 + 一句推进问题（"那……呢？"），越往后越大，终点是"全世界只有一家 / 只有几家"的那一环。
   - **揭晓与收尾**：用"所以回到开头"正面回答开头问题 → 讲另一面或反转 → 一句话回到那个小东西 → 一句克制、能截图的结论 → 落款 `我是逻辑黑箱。`（**禁止"关注我 / 带你看懂"**）。
   - **放宽项**：数字 ≤30 个，金额可以开场，可以讲中美对比；但每个大数字后面都要紧跟翻译。
   - **禁用词**：死穴、反派、物理墙、硬核、死死摁住、离谱、癫、炸裂、慢着等（`qc.py` 判红）。
   - **封号级红线不变**：买卖建议、目标价、站外导流、承诺收益、煽动句式。
2. 必跑质检（**0 红**才放行；跟拍稿必须带 `--source`）：
   ```bash
   python3 ~/.gemini/config/skills/产业拆解视频/scripts/qc.py <proj>/script.md --tier long --brand heixiang --source <proj>/source.txt
   ```

### 关 2 · 一键批量配音 + 长片自动分块 + 自动字幕（1 条命令）
```bash
python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
  --profile feimao-full --out <proj> --max-chars 14 --keywords "公司名,核心词1,核心词2"
```
- 自动完成：拆段 → 英文缩写防误读 → 长段超 210 字自动按句分块调用豆包（45s 超时 + 3 次重试 + 缓存复用）→ 拼合 `-15 LUFS` → 输出含全局时间戳与 `suggested_acts`（长片自动按 ~18–24s 切分多幕）的 `assets/audio/timeline.json` → 自动生成 `assets/captions.js`（**零手写字幕**）。

### 关 3 · 一键脚手架 + 只写分幕创意 `act01.js..actNN.js` + 整轨拟音
1. 按题材选定风格（同一天连发不撞风；硬件→`exploded-hardware`、版图→`geo-tactical-map`、洗牌→`physics-sandbox`、商战→`boardgame-diorama`、公告→`editorial-collage`、产线→`factory-3d`、快讯硬账→`news-blackgold`），一键生成工程骨架：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-full --style <style_id> --aspect 3x4 \
     --company "<公司名>" --title "<四字上行|四字下行>" --sub "<反差事实一句>"
   ```
   - 自动拷贝静态 `core.js`、`engine.js`、`gsap.min.js`、`bgm`，并生成 28 行 `stage.html`、62 行 `captions.html`、内置封面 `cover.html`、`index.html` 与全部 `assets/act01.js..actNN.js` 桩文件。
2. 输出 **15 行精简节拍清单**（时间段｜关键词｜画面动作｜SFX；用户要求直接出片则自查后直接开工），再逐批编写 `assets/act01.js`..`actNN.js`：
   - 善用 `VFX.style.*` 与 `VFX.drawOdometer` / `drawStampSlam` / `drawWarmArchiveCard` / `drawHalfCatBadge` / `VFX.nearestBeat` / `VFX.beatPulse`（已自动注入 `bgm_beats.js`）；需要真实官网/公告/UI 动效卡片时，可用 `hyperframes capture <url>` 或 `hf_toolkit.py add-overlay` 挂入 `z-index:25` 槽位；
   - **按叙事推进动作，3–5 秒作为巡检间隔**，核心数字与砸章精确踩在 `timeline.json` 的 `words[].start` 上；
   - 画面极简少字（单标签 3–6 字），严禁复述口播或写 `注：...`。
3. 写 `assets/audio/events.json`，一键合成整轨 `sfx.wav` 并自动在反转/金句前切出 `0.25s` BGM 真空静音（再重跑一次 `scaffold_video.py` 自动挂载 `sfx.wav` 与 `bgm_ducked.mp3`，加不覆写 act 默认保护）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/mix_sfx.py \
     --duration <总时长> --events <proj>/assets/audio/events.json --out <proj>/assets/audio/sfx.wav \
     --bgm-in <proj>/assets/bgm/<bgm>.mp3 --bgm-out <proj>/assets/audio/bgm_ducked.mp3 \
     --vacuums "<反转秒数1>,<封顶秒数2>"
   ```

### 关 4 · 一键守门 + 最严厉反对者红队质检 + 渲染母带 + 交付
1. 守门 + 抽帧拼图/DOM 元素清单 + 洋葱皮动效轨迹图（一次最多 10 帧覆盖封面与各幕中点）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-full --snapshot --keyframes
   ```
   用 `read_file` 按手机缩略图视角审看 `<proj>/snapshots/contact-sheet.jpg` 与 `keyframes-ghost.png` 并核查 `assets/captions.js`（多版封面选版可用 `hf_toolkit.py compare`，终渲前可开 `hyperframes preview <proj>` 拖时间轴验卡点）。
2. **强制红队自检（遵循全局规则 `video-adversarial-qc.md`，未过严禁交付）**：扮演「最严厉的反对者 / 毒舌总编」，一票否决核查四项——①画面是否单调/PPT化/缺具象动态视觉隐喻与传播力；②画面/文字/字幕/内容是否有错漏、重叠、劈字或标点残渣；③凡判定偏素或枯燥，必须先自行升级画面与封面并复验抽帧；④是否达到一条合格好视频的标准。
3. 顺序渲染 30fps MP4（**一次只渲一条**）+ 自动母带响度修正 + 导出第 0 帧 `cover.png`：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-full \
     --render <proj>/output-3x4.mp4 --auto-master
   ```
   逐段复核成片和旧片差异，记录问题、修改及复验时码。抽帧和响度合格后仍需完整看听。
4. 交付物：成片链接 + 独立 `cover.png` + **单行「标题 + 5 个标签」**（标题 = 一个问题 + 一个人人认识的名字；封面主字 ≤12 字，写成问题或反差，不放"不作投资建议"这类研报元素）（紧跟标题后，共 5 个，严禁出现 `#A股 / #财经 / #研报 / #财报 / #投资`）+ 简明红队自检与返工记录。

---

## 三、稳定出片硬护栏（防卡死 / 防断流，全局强制）
1. **单文件 ≤220 行、单轮最多写 2 个 `actXX.js`**：严禁把整片塞进单个大 HTML，长片按 `suggested_acts` 拆成若干小幕分轮落盘。
2. **禁止读取大体积旧源码**：常规出片只需看 `_video-core/docs/INDUSTRY-ENGINES-API.md`，不读冗余旧文档。
3. **多条视频隔离执行**：若同一次指令需产多条视频或叠加长公众号，务必用独立子任务/独立会话逐条隔离执行，且渲染严格串行。
