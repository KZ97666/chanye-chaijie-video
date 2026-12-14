---
name: 半只肥猫3D视频
description: 专供独立旗舰账号「半只肥猫」的 16:9 电影级黑棚硬核科技拆解视频流水线（v9.0 全动效无框电影图形 × 统一黑棚写实摄影融合版，以华为昇腾950 EP1/EP2 最终定稿为黄金标杆，与「逻辑黑箱」「胖虎的花房」100% 彻底隔离）。默认采用「45–55 张零重复黑棚写实大片 + cinema-webgl.js（2.5D 视差/USM 锐化/Sobel 扫光/边缘 3% 羽化）+ black-studio-cinema.js v9.0 无框电影动效（50/50 实景竖劈、等离子发光横条、实景阶梯柱图、实时机理仿真、光学放大镜、限频 2.5D 暖纸卡、真空静音大字墙）+ 永久锁定 4 秒黑棚硅晶圆金属片尾」架构；永久拉黑 10 大负面 PPT 模板与低模代码积木，强制同集+跨集反模板化轮换，内置 vo_batch.py 读音纠偏与自动风险审计/切片抽听（昇腾→升腾第一声、灵衢→灵渠）+ 豆包 3.0 原速棚录 EQ + 3 段电影 BGM + 两遍 -15 LUFS 母带。触发词：半只肥猫3D视频、半只肥猫视频、用半只肥猫做、16:9 3D视频、黑棚硬核拆解、Three.js视频。
---

# 半只肥猫 · 16:9 黑棚写实电影动效流水线（v9.0 · 昇腾 EP1/EP2 定稿标杆版）

> 开工先读[视频制作负面清单](../_video-core/docs/VIDEO-REDLINES.md)。禁止图片位移冒充视频、PPT 套版及跨片复用同一模板。分镜对比往期，按本期问题重做构图和动作。正式输出须通过源码、成片画面检查并由制作者完整看听。旧示例的固定节拍和排版与本清单冲突时，以清单为准。

本技能专供独立旗舰账号 **「半只肥猫」**，定位 **6–9 分钟高密度、风趣幽默、16:9 横屏电影级硬核科技/硬件物理拆解**（同步适配正中 `3:4` 信息流封面裁切），与「逻辑黑箱」「胖虎的花房」**100% 彻底隔离**。

> **开工必读 2 份权威手册**：
> - `~/.gemini/config/skills/_video-core/docs/ANTI-PPT-AND-QUALITY-SPEC.md`（**负面 PPT 模板 10 大黑名单 + 同集/跨集反模板化轮换 + 读音与整体质感 6 维标尺**）
> - `~/.gemini/config/skills/_video-core/docs/FEIMAO-3D-ENGINES-API.md`（`black-studio-cinema.js v9.0` + `cinema-webgl.js` 无框动效 API 速查）

> **v9.0 最高铁律（第 0 条全局第一位一票否决，其余以昇腾 950 EP1/EP2 最终定稿为基准）**：
> 0. 禁止图片位移冒充视频，时长不限。只用微推、粒子、扫光或镜头切换撑静图均须返工。
> 1. **100% 统一黑棚写实摄影宇宙（永久禁用低模积木与扁平线框图）**：**永久禁止**用 Three.js 基础几何体（`BoxGeometry / CylinderGeometry / TorusGeometry`）手搓简陋 3D 积木、白棍子，以及任何黑底扁平矩形流程图/代码手画简陋物理球——全片 100% 使用纯黑 `#000000` 高精无字工业/隐喻摄影大片（`45–55 张`，**全片严格 0 重复**），全部走 `cinema-webgl.js`（2.5D 视差 + Native 1920×1080 USM 锐化 + Sobel 金属扫光 + **外框 3% 无缝羽化**）；
> 2. **彻底清零 10 大负面 PPT 模板（融合无框动效，同时告别纯 v8 极简幻灯片）**：
>    - 永久禁用：圆角描边对比双卡、三列圆角 KPI 盒、左侧竖线 `|` 大纲+右摆图母版、套框口播复述条、顶部全宽进度条、自嗨标签；
>    - 同时避免矫枉过正成纯 v8 的“裸图 + 纯黑孤数字幻灯片”——核心数据与机理必须以 **全动效无框电影图形** 长在实景大片上（`50/50 实景双图竖劈 + 中央流光脉`、`drawGlowBar` 等离子横条、实景叠加阶梯柱状图 + `drawStamp` 倾斜印章、实时粒子流/电弧/坏点/绕行物理仿真、`drawLoupe` 光学放大镜）；
> 3. **彻底反模板化（单片多变奏 + 跨系列换封面 + 同系列保留品牌识别）**：
>    - **破单片同模**：单条视频绝不从头到尾用同一排版！在 **6 大排版网格**（`L1` 纯影院呼吸 / `L2` 对角非对称 / `L3` `drawLetterbox` 2.39:1 宽银幕 / `L4` `drawDiagonalSplit` 斜切或非均分劈屏 / `L5` 空间环绕 / `L6` `drawBleedBackdropText` 巨字景深穿插）间动态轮换，**单镜头禁止超过 `3.5–5s` 静止无推进**，绝不沦为“图片慢放大 PPT”；
>    - 同一系列保留标识和字体，每集重排主物件、视线、机位和标题。禁止照搬版式。
>    - **真实硬件外观锚定**：凡拆解真实芯片、机柜或超节点（如昇腾 950 / Atlas 950 SuperPoD），严禁用科幻假机柜敷衍，必须以官方真实外观/棚拍为严格参考锚点；`drawWarmDossierCard` 全片严格限用 **1–2 次**；
> 4. **零闪黑硬切 + 暗幕可读性保护**：日常镜头一律采用干脆 **电影硬切**（大章转折配 `drawFlareCut` 瞬时眩光），严禁每镜插 `0.28s` 闪黑；凡在硬件高光上叠无框大字，必先铺 `drawTopBotScrim` / `drawSideScrim` 渐变暗幕；`drawLoupe` 自动带黑底描边标签、`drawOdometer` 内置 CJK 全角字宽保护与隐藏防穿帮；
> 5. **风趣诙谐口播灵魂**：保留硬核物理与算账增量，遵循 `_video-core/docs/SCRIPT-PLAYBOOK.md` 爆款八条，注入「懂行老哥饭桌聊天」的接地气比喻与反常识算账，绝不写成干巴巴的行业研报；
> 6. **读音零翻车闭环**：口播正文一律写中文分数/范围/比较词（`三分之一`、`35 到 70`、禁写 `1/3`、`35-70`）；`vo_batch.py` 自动执行 `TTS_PRONUNCIATION_MAP`（`昇腾→升腾` 第一声、`灵衢→灵渠`、`μm→微米`、`℃→摄氏度`）+ 语境安全字幕还原 + `PRONUNCIATION AUDIT` 风险报告 + `--audit-words auto` 切片抽听验证；
> 7. **永久锁定 4 秒硅晶圆金属片尾**：由 `scaffold_video.py` 自动拷贝 `_video-core/brands/feimao/emblem_b_wafer_master.jpg` + `outro_sfx.wav` 并自动挂载末尾 `renderLockedOutro`，绝不临时重画线框片尾；
> 8. **16:9 兼顾正中 3:4 封面安全区**：核心主标/公司名/系列色带锁死正中 `x: 621–1299`，同步输出 `cover.png`（16:9）与居中裁切 `cover-3x4.png`。

---

## 一、独立隔离参数与 v9.0 锁定值

| 项 | 半只肥猫 v9.0 锁定值 | 说明 |
|---|---|---|
| **默认画幅与时长** | **`16:9`（`1920×1080`, 30fps）· 黄金时长 6–9 分钟** | 节奏紧凑零注水；字幕 52px 无框居中 + 底部柔暗幕，单行 `≤18 字` |
| **默认主引擎（v9.0）** | **`black-studio-cinema.js` v9.0 + `cinema-webgl.js`** | 全片黑棚写实摄影 + WebGL 2.5D/Sobel/USM/边缘羽化 + 全套无框电影动效原语 + 内置锁定 4s 片尾 |
| **永久品牌片尾资产** | `_video-core/brands/feimao/emblem_b_wafer_master.jpg` + `outro_sfx.wav` | `scaffold_video.py` 一键自动拷贝并接入最后 `4.00s`（预烘焙母版 `feimao_outro_4s.mp4` 同目录归档） |
| **默认主声纹（H1）** | **豆包 3.0 · 刘飞 3.0**（`--profile feimao-3d` · `rate=0` · `-15.0 LUFS`） | 棚录 EQ + `TTS_PRONUNCIATION_MAP` 纠偏 + `--audit-words auto` 切片抽听；备选 H3 大壹 3.0 |
| **能量递增 3 段式 BGM + 节点音效** | `05-industrial-cinematic.mp3`（1–2 幕）→ `01-tech-live.mp3`（3–4 幕）→ `02-the-complex.mp3`（5–7 幕递增至高潮） | **严禁后半段用软绵绵的慢速环境音掉气场！** `-15.5 LUFS` 交叉淡化 + `2400Hz -3dB` 人声切让（`vol=0.25→0.29` 递进）+ **55–65+ 处高存在感节点拟音**（重低音/机械咔哒/激光/告警/印章）+ 高潮前 `0.30s` 真空静音 |
| **品牌与防串台** | 仅署 **`半只肥猫`**（右上 28%–42% 低存在感角标 + 封面底栏 + 锁定 4 秒金属片尾） | 严禁出现 `逻辑黑箱`、`胖虎的花房`、`产业快拆`、`60S` |

---

## 二、v9.0 四关电影工业流水线

### 关 1 · 跨集差异化承诺 + 6–9 分钟高诙谐口播稿 + 质检
1. 开工先写 **6 行「本片专属视觉与排版差异化承诺表」**（对比前 2 集明确本片排版基调、开场钩子、路线图形式、主点缀色相、核心图表形态、封面主体和机位，杜绝单片同模与全系列单一排版）。
2. 读 `_video-core/docs/SCRIPT-PLAYBOOK.md`（爆款八条），把目标字数控制在 **`2,200–3,200 字`（~6.5–9.0 分钟）**；口播正文严格消灭 `1/3`、`35-70`、`>90%` 等易误读符号。
3. 跑 `qc.py <proj>/script.md --tier long --brand feimao` 保证 **0 红灯**。

### 关 2 · 读音纠偏配音 + 切片审计 + 声纹包络 + 45–55 张零重复黑棚大片
1. 跑批量配音与自动读音审计（自动纠偏 `昇腾→升腾`、`灵衢→灵渠` 并在字幕语境安全还原，同时导出高危专名 `2.2s` 切片）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
     --profile feimao-3d --out <proj> --max-chars 18 --keywords "<主体词,核心词>" --audit-words auto
   ```
   - 必查 `PRONUNCIATION AUDIT` 输出（零 `SYMBOL-RISK`，新品牌异体字/生僻词逐个核验 `assets/audio/audio_audit/` 切片确认零错音），并人工复查 `assets/captions.js` 零劈字。
2. 提取 30fps 声纹包络驱动 WebGL 高光呼吸：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/audio_envelope.py <proj> --fps 30
   ```
3. 一键生成工程骨架（自动拷贝 `black-studio-cinema.js`、`cinema-webgl.js`、`emblem_b_wafer_master.jpg`、`outro_sfx.wav` 与 4s 片尾挂载）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-3d --style black-studio-cinema --aspect 16x9 \
     --company "<主体名>" --title "<上行|核心大字|下行问句>" \
     --series-tag "<系列名 0N>" --series-color "<本集主色Hex>"
   ```
4. 按逐句分镜表并行生成 **45–55 张统一纯黑 `#000000` 影棚光影、无文字、零重复的高精写实大片**（`assets/img/*.jpg`），并在 `assets/studio-core.js` 中注册 `MANIFEST`（含 `feimaoOutro: "assets/img/emblem_b_wafer_master.jpg"`）。

### 关 3 · 无框全动效分幕编排 `act01..actNN.js` + 电影混音
1. 按章节分幕编写 `assets/act01.js..actNN.js`（**单文件 ≤220 行、单轮最多写 2 个文件**）：
   - 严格遵循 `ANTI-PPT-AND-QUALITY-SPEC.md`：零圆角对比双卡、零三列 KPI 盒、零左竖线大纲母版、零扁平线框流程图、零低模 3D、零闪黑切镜；
   - 根据工艺动作决定构图，关键变化对准 timeline.json 的旁白锚点。
   - 硬件高光叠字必配 `S.drawTopBotScrim` / `S.drawSideScrim`。
2. 混音 + 节拍同步：合成 3 段式电影 BGM（`bgm_ducked.mp3`，含高潮前 `0.25s` 真空静音）+ 克制空间拟音 `sfx.wav` + 末尾 `outro_sfx.wav`；运行 `hf_toolkit.py beats <proj>` 从混音后 BGM 提取节拍注入 `assets/bgm_beats.js`，分幕中用 `STUDIO.nearestBeat` / `STUDIO.beatPulse` 让炫光切镜与高光脉动同时踩在口播与音乐重拍上；若本集需高阶动态图表/WebGPU 光流，可用 `hf_toolkit.py add-overlay` 挂入 `z-index:25` 原生 Registry 槽位（重跑一次 `scaffold_video.py` 自动挂载音频与槽位，已有 `act*.js` 不覆写）。

### 关 4 · 静态反 PPT 守门 + 红队 24+ 帧原图/洋葱皮复核 + M4 并行渲染 + 两遍响度母带
1. 先跑静态守门 + 抽帧/元素清单 + Canvas/WebGL 洋葱皮轨迹图（自动校验 ≤260 行、确定性、Shadow 清零、反低模 `[ANTI_LOWPOLY]`、反大框 PPT `[ANTI_PPT]`、锁定片尾检查与 HyperFrames v0.10 lint）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-3d --snapshot --keyframes
   ```
   （封面多版对比可用 `hf_toolkit.py compare`，终渲染前可开 `hyperframes preview <proj>` 拖时间轴验高潮卡点。）
2. 抽取 **24–36 帧**覆盖封面、每一幕高密数据/机理帧、切点边界（核查 **0 黑屏帧**）与锁定 4 秒片尾，先看 `contact-sheet*.jpg` 与 `keyframes-ghost.png`，**再至少 `read_file` 直看 4 张原尺寸 PNG 单帧**（严查亮底压字、警戒线碰撞、滚轮串位、PPT 边框残影与跨集撞版）；发现问题必须先修到位并复验。
3. 顺序渲染 30fps MP4（一次只渲一条；M4 16GB 实测 `--workers 2` 较单核提速 **3.68×** 且零 OOM）：
   ```bash
   hyperframes render <proj> -o <proj>/output-raw-16x9.mp4 --fps 30 --workers 2
   ```
4. 两遍线性 `loudnorm` 校准至 `-15.0 LUFS / ≤ -1.5 dBTP`（`-c:v copy -movflags +faststart`），同步导出 `cover.png`（16:9）与居中裁切 `cover-3x4.png`，复核抽帧和整片后按固定格式交付（单行 `标题 + 5 个去财经敏感词标签` + 简明红队自检与返工记录）。
   交付前对母带执行 `python3 ~/.gemini/config/skills/_video-core/scripts/visual_check.py "$final" --project "$proj" --profile feimao-3d --record`。疑点未处理完时停止交付。

---

## 三、可选模块：黑棚主理人「4 节点克制出镜」规范（私有本地库）

当用户要求在本集加入**真人主理人出镜 / 个人 IP** 时，严格遵循以下黑棚原生融合规范（**严禁在 16:9 硬核黑棚正片里塞入 Q 版/3D 卡通手办或常驻角落小圆圈**）：

1. **私有资产库路径与隐私铁律**：
   - 本地固定目录：`/Users/leo/.gemini/private-ip/feimao-host/`（索引见 `manifest.json`，含 7 个纯黑 `#000000` 影棚统一穿搭/暖金轮廓光标准情绪位 `base/host_*.jpg`，并预留 `live_clips/*.mp4` 未来实拍微动作平滑升级槽位）；
   - **绝对隐私隔离**：个人肖像库**绝不放进 `_video-core/`，绝不提交或推送至任何远端 Git 仓库**（仅在本机渲染工程中按需拷贝至当集临时 `assets/img/`）。
2. **4 节点克制出场配额（全片总露面严格控制在 `4%–6%`，约 4–5 次 / 15–22 秒）**：
   - **节点 1 · 开场硬件/道具同框定调（每期仅定制 1 张，露面 `1.8–2.2s`）**：以 `manifest.json` 的 `face_anchor_refs` 锁死五官与双兜黑衬衫，在纯黑影棚/暗黑机房光影中生成 1 张主理人与本期核心道具（如掀开服务器盖板、审视打印报告单/平板曲线、端详芯片）同框的 16:9 大片，静图只供构图，用实拍或机构拆解呈现动作，按需配 `drawFlareCut` 炫光 **Match-Cut** 切入正片硬件/暖纸档案卡；
   - **节点 2 · 中段 2–3 处第一人称吐槽/反常识节点（100% 复用 `base/` 基础库，每次 `2.2–2.8s`）**：仅卡在口播出现“我 / 咱们 / 吐槽 / 泼冷水”的句子（如「我也心里咯噔了一下」「又欠一期」「咱们必须保持清醒」），按 `gaze` 方向选对应情绪位，以 **暖金斜切光刃纯黑视窗（`drawDiagonalSplit`）** 滑出，同时将原片主体文字/图表向反方向平滑避让（零遮字、零挡柱、字幕锁居中）；
   - **节点 3 · 真空静音金句与高密度机理拆解（强制退场）**：高密数据对比、物理仿真与真空静音大字墙期间，人物 100% 退场不抢戏；
   - **节点 4 · 结尾微笑致意 → 锁定 4 秒硅晶圆片尾（复用 `host_06_outro_smile`，`2.8–3.3s`）**：卡在最后一句「这里是半只肥猫，下期见」，纯黑 `#000000` 以有表情变化的动态镜头渐隐，缺素材时直接切，零缝隙升起锁定 4 秒硅晶圆金属片尾，将主理人长相与品牌徽标深度绑定。
3. **平滑演进到实拍动态 + 本地离线抠像**：未来用户补拍 1 分钟暗房无台词 3 秒微动作循环并存入 `live_clips/*.mp4` 后，可直接用本机离线 CoreML 抠像（零云端上传）：`python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py host-cutout <clip.mp4> -o <cutout.webm>`，配合 `hyperframes media-treatment` 统一黑棚光温，并利用 `z-index:25` 槽位实现“巨字/数据穿插在人物背后”的电影景深层（HyperFrames `v0.10.17+` 已修复 `<video>` 片段内存泄漏）。
