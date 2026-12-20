---
name: 半只肥猫3D视频
description: 半只肥猫3D视频、半只肥猫视频、商业正片、16:9 黑棚科技与 AI 硬件拆解、4:3 商业正片（feimao-bef）。用实物机理、可复算代价和反例讲清技术取舍。保留刘飞原速与硅晶圆片尾（商业正片走 4:3 首帧 12 帧封面）。
---

# 半只肥猫 · 16:9 黑棚写实电影动效流水线（v9.0 · 昇腾 EP1/EP2 定稿标杆版）

## 开工与交片

开工第 0 步：先 `read_file` 查看黄金视觉白名单标杆库 [benchmarks/feimao/](../_video-core/benchmarks/feimao/README.md)（`benchmark_01_ascend_macro.jpg`、`benchmark_02_ascend_cover.png`、`benchmark_03_haiguang_cycles_3d.jpg`、`benchmark_04_haiguang_optical_macro.png`），再读[视频制作负面清单](../_video-core/docs/VIDEO-REDLINES.md)与[传播力×深度×惊喜感手册](../_video-core/docs/CREATIVE-EXCELLENCE.md)。新片按[三账号制片流程](../_video-core/docs/DIRECTOR.md)和[口播手册](../_video-core/docs/SCRIPT-PLAYBOOK.md)执行。保留定稿和锁定音轨。禁止图片位移冒充视频、PPT、跨片套版和假口播。旧项目局部修订只处理获准区间。原片只读，脚手架和离线试排另开目录。下方语音命令试排时加 --mock 并指定新目录，未经授权不调用外部收费服务。**注意：Antigravity 内置 `image-generator`（Nano Banana）完全免费且强制启用，严禁自我阉割成“纯 Python 代码零生图素模”或退回 Pillow 静态叠字封面！**

### 零塑料 3D 三路硬分流与实物查证铁律（2026-12-20 永久锁死）
0. **开工第 0 步 · 先查最新实物参考与开源 3D 模型（禁止脑补画黑盒）**：不知道目标芯片、液冷机柜、光模块或设备实际长相时，必须先用 `search_web` 查最新实物拆解/发布会实拍写出 5–8 条《实物结构单》（分区、接口、材质色差），优先检索开源 CC0 `.glb/.obj/.stl` 工业模型导入 Blender，再用《实物结构单》驱动免费内置 `image-generator` 生成底材与 90° 正交贴图。
1. **路线 A · 高精密微距特写 / 异形器件 / 封面（默认主视觉）**：必须用 **免费内置 `image-generator`** 生成纯 `#000000` 黑棚摄影级写实底材，送入 HyperFrames v9.0（`black-studio-cinema.js` + `cinema-webgl.js`）演动态粒子、光路、剖面引线与数据机理（对标昇腾 950 EP1–EP3 / 英伟达 Vera Rubin）；**严禁拿 Blender 素模硬仿复杂微距器件**。
2. **路线 B · 必须真空间抽拉/拆装的实体硬件（占全片 25%–40%）**：直接从 **`_video-core/templates/feimao_cycles_shot_template.py`** 起手，唯一调用 **`_video-core/scripts/feimao_cycles_3d.py`**（**强制 Cycles Metal GPU + `use_persistent_data` + OIDN + `ShaderNodeBevel` + Crevice AO + 免费内置 `image-generator` 90° 正交贴图 `assets/tex/*.jpg` + 四层高密零件/外部 CAD + 纯 `#000000` 融黑地面**）；**物理禁止 `BLENDER_EEVEE` / `use_raytracing=False` / 发光灯条**；动画必须原生 1:1 帧率直渲、用 `key_damped_slide()` 物理阻尼落位、镜头与零件动作交叠错峰（远→中→微距递进）并精准踩实录拟音（`≤ 0.05s`）。
3. **路线 C · 抽象软件/架构概念（Agent 沙盒、KV Cache、协议总线）**：**永久移出 Blender 3D 范围**，改用动态拓扑/数据流/摄影实景隐喻，严禁强造“发光黑方块阵”。
4. **Gate A 硬断点（禁止 AI 自审自过）**：3D 脚本默认只跑 `--mode preview`，自动过 **`_video-core/scripts/blender_3d_guard.py`** 拦截并生成 `gateA_*_vs_benchmark.png` 左右标杆对照图发给用户，**必须等用户明确点头并写入 `gateA.approved` 后**，才允许跑全片视频渲染（`verify_ship.py --render` 会硬拦截未获批的 3D 项目）。

首稿、配音后和交付前分别用 director.py 读台本、时间轴及候选片。发现闪字或异常字时须回听并按原声校准。工具不能验真或替代通看通听。交付记录含来源、平台未验项、合作披露及发布后单变量复盘计划。

先保留昇腾 EP1/EP2 的材质、阅读层次和解释力，按本期证据重构镜头。先做最难的一段因果动画。高精度工业实拍、真实部件运动或带比例尺的仿真均可，示意须标明。只在需要解释差额时叠图。既不靠整机自转、视差和扫光撑时长，也不靠切图次数交差。黑棚实物禁止廉价积木和扁平占位。服从 [画质与读音细则](../_video-core/docs/ANTI-PPT-AND-QUALITY-SPEC.md)，接口见 [引擎说明](../_video-core/docs/FEIMAO-3D-ENGINES-API.md)。主体公司和主标保留在中心安全区 x=621–1299。

## 一、独立隔离参数与 v9.0 锁定值

| 项 | 半只肥猫 v9.0 锁定值 | 说明 |
|---|---|---|
| **默认画幅与时长** | **`16:9`（`1920×1080`, 30fps）· 深拆参考 6–9 分钟，按证据调整** | 节奏紧凑零注水；字幕 52px 无框居中 + 底部柔暗幕，单行 `≤18 字` |
| **默认主引擎（v9.0）** | **`black-studio-cinema.js` v9.0 + `cinema-webgl.js`** | 全片黑棚写实摄影 + WebGL 2.5D/Sobel/USM/边缘羽化 + 全套无框电影动效原语 + 内置锁定 4s 片尾 |
| **永久品牌片尾资产** | `_video-core/brands/feimao/emblem_b_wafer_master.jpg` + `outro_sfx.wav` | `scaffold_video.py` 一键自动拷贝并接入最后 `4.00s`（预烘焙母版 `feimao_outro_4s.mp4` 同目录归档） |
| **默认主声纹（H1）** | **豆包 3.0 · 刘飞 3.0**（`--profile feimao-3d` · `rate=0` · `-15.0 LUFS`） | 棚录 EQ + `TTS_PRONUNCIATION_MAP` 纠偏 + `--audit-words auto` 切片抽听；新片固定刘飞，不自动切换音色 |
| **混音** | 依动作设计机械声与环境声，解释处让出人声 | 逐段试听，拟音、变奏及停顿无数量要求 |
| **品牌与防串台** | 仅署 **`半只肥猫`**（右上 28%–42% 低存在感角标 + 封面底栏 + 锁定 4 秒金属片尾） | 严禁出现 `逻辑黑箱`、`胖虎的花房`、`产业快拆`、`60S` |

---

## 二、v9.0 四关电影工业流水线

### 关 1 · 同一技术改变了谁的成本或时间
1. 对照前两期首句、核心动作和结论。重做重复的起手式。先写一笔可复算的账，列证据及什么条件会推翻结果。
2. 用实际读速排正文，单机制可以缩短，完整论证不硬卡。范围、分数和单位口语化。核对技术名词与日期。
3. 跑 `python3 ~/.gemini/config/skills/产业拆解视频/scripts/qc.py <proj>/script.md --tier long --brand feimao`。跟拍稿另加 --source。

### 关 2 · 读音、时间轴与关键动作验证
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
4. 逐镜登记素材出处、用途和真实动作，按需注册 MANIFEST。静图只供封面、参考或可核对证据，图集数量不作验收项。

### 关 3 · 无框全动效分幕编排 `act01..actNN.js` + 电影混音
1. 按章节分幕编写 `assets/act01.js..actNN.js`（**单文件 ≤220 行、单轮最多写 2 个文件**）：
   - **「25–40% Cycles 原生 1:1 特色真 3D + 60–75% 多版式因果仿真」混剪铁律（2026-12-20 升级）**：真 3D 只用在 3–4 个核心机械/物理节点且原生 1:1 帧率直渲（**严禁 `minterpolate=mi_mode=blend` 3–6 倍拉慢致 6Hz 频闪**；半只肥猫硬件 3D **唯一使用 `_video-core/scripts/feimao_cycles_3d.py` 走 Cycles Metal GPU + 90° 正交贴图 + 零发光灯条**，彻底废除 EEVEE 关光追素模）；其余时段用免费内置 `image-generator` 黑棚微距底材 + 动态机理、实景隐喻斜切、限频 1 次暖纸档案、全屏数据竞速、良率/温场/力学仿真与 2.39:1 宽银幕路线图交替推进；
   - **动效密度与干脆节奏**：单步入场/展开提速至 **`0.45–0.85s`**，每 **`3–5s`** 按口播语义给一次有明确方向感的新动作或递进反馈（分步高亮、脉冲游标、数值/曲线推进），避免 1 秒画完后原地空停；
   - **工程防回归**：`STUDIO.drawText()` 默认居中，凡左对齐必显式传 `align: "left"`；`studio-core.js` 必同时向 `CINEMA_V8.preloadImages` 预加载 `feimaoOutro`，避免锁定 4 秒硅晶圆片尾漏图；
   - 严格遵循 `ANTI-PPT-AND-QUALITY-SPEC.md`：零圆角对比双卡、零三列 KPI 盒、零左竖线大纲母版、零扁平线框流程图、零低模 3D、零闪黑切镜；
   - 根据工艺动作决定构图，关键变化对准 timeline.json 的旁白锚点。
   - 硬件高光叠字必配 `S.drawTopBotScrim` / `S.drawSideScrim`。
2. 拟音精确对应机械动作，音乐在读数与推理处让位，outro_sfx.wav 对准片尾。按需用 hf_toolkit.py beats 读实际成品音乐，检查重拍不抢单位。

### 关 4 · 静态反 PPT 守门 + 红队 24+ 帧原图/洋葱皮复核 + M4 并行渲染 + 两遍响度母带
1. 先跑静态守门 + 3D 防塑料门禁（`blender_3d_guard.py` 已内置接入 `verify_ship.py`，自动拦截 EEVEE/零贴图/发光条/低模积木/灰地板与未获用户批准的 Gate A）+ 抽帧/元素清单 + Canvas/WebGL 洋葱皮轨迹图：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-3d --snapshot --keyframes
   ```
   （封面多版对比可用 `hf_toolkit.py compare`，终渲染前可开 `hyperframes preview <proj>` 拖时间轴验高潮卡点。）
2. 抽取 **24–36 帧**覆盖封面、每一幕高密数据/机理帧、切点边界（核查 **0 黑屏帧**）与锁定 4 秒片尾，先看 `contact-sheet*.jpg` 与 `keyframes-ghost.png`，**再至少 `read_file` 直看 4 张原尺寸 PNG 单帧**（严查亮底压字、警戒线碰撞、滚轮串位、PPT 边框残影与跨集撞版）。**同时执行「负面清单执行审核 + 号主发片一票否决审」**：自动质检全过与 BGM 压低只算工程下限，必须把账号当成自己的，从观众第一眼观感核查是否仍有**「PPT 套黑底」工程感**、**构图重心失衡**或**镜头调度呆板像翻页**；自己不敢点发布则一律判 `REWORK`（重调复审）或 `HOLD`（如实报阻塞与升级建议），绝不带着工程感交片。
3. 顺序渲染 30fps MP4（一次只渲一条；M4 16GB 实测 `--workers 2` 较单核提速 **3.68×** 且零 OOM）：
   ```bash
   hyperframes render <proj> -o <proj>/output-raw-16x9.mp4 --fps 30 --workers 2
   ```
4. 两遍线性 `loudnorm` 校准至 `-15.0 LUFS / ≤ -1.5 dBTP`（`-c:v copy -movflags +faststart`），同步导出 `cover.png`（16:9）与居中裁切 `cover-3x4.png`，复核抽帧和整片后按固定格式交付（单行 `标题 + 5 个去财经敏感词标签` + 简明红队自检与返工记录）。
   交付前对母带执行 `python3 ~/.gemini/config/skills/_video-core/scripts/visual_check.py "$final" --project "$proj" --profile feimao-3d --record`。疑点未处理完时停止交付。

---

## 三、可选主理人出镜（私有本地库）

当用户要求在本集加入**真人主理人出镜 / 个人 IP** 时，严格遵循以下黑棚原生融合规范（**严禁在 16:9 硬核黑棚正片里塞入 Q 版/3D 卡通手办或常驻角落小圆圈**）：

1. **私有资产库路径与隐私铁律**：
   - 本地固定目录：`/Users/leo/.gemini/private-ip/feimao-host/`（索引见 `manifest.json`，含 7 个纯黑 `#000000` 影棚统一穿搭/暖金轮廓光标准情绪位 `base/host_*.jpg`，并预留 `live_clips/*.mp4` 未来实拍微动作平滑升级槽位）；
   - **绝对隐私隔离**：个人肖像库**绝不放进 `_video-core/`，绝不提交或推送至任何远端 Git 仓库**（仅在本机渲染工程中按需拷贝至当集临时 `assets/img/`）。
2. 人物只在提出质疑、亲手操作、给出判断时出现。实拍或有一致动作的授权素材优先，无任务即退场。不得用滑动人像、循环口型替代真实演出。数据密集处让画面给证据。出镜次数和占比不作验收项。保留锁定的四秒片尾。

---

## 四、商业正片（`feimao-bef` · 4:3 B＋E＋F 深度管线）

除上方默认 16:9 黑棚 v9.0 流水线外，半只肥猫同时拥有独立命名的 **「商业正片」** 管线（预设 `feimao-bef`，克隆自逻辑黑箱 `heixiang-bef`），适用于商业机制追踪、多方关系与口径拆解类深度片：

| 项 | 「商业正片」（`feimao-bef`）锁定值 | 说明 |
|---|---|---|
| **管线名与预设** | **商业正片**（`--profile feimao-bef`） | 对话触发词：`商业正片` / `半只肥猫商业正片` |
| **画幅与帧率** | **`4:3`（`1920×1440`）· `24 fps`** | 与 `heixiang-bef` 完全一致 |
| **封面与首尾** | **首帧 12 帧内置封面（`0.5s`）** | `cover_dur=0.10s`、`tail_pad=0.60s`，不强挂 4 秒片尾 |
| **配音与响度** | **豆包 3.0 · 刘飞 3.0（`--profile feimao-bef` · `rate=0`）· `-15.0 LUFS`** | 固定半只肥猫刘飞 3.0 原速，禁止回退 2.0 或大壹 3.0；默认离线试排，付费合成需明确授权 `--allow-paid-tts` |
| **编导与画面** | **禁套固定视觉模板 · `return` / `layers` 2 种叙事框架 + B＋E＋F 人物 + Blender 4.5 真 3D 拆解** | 完整手册见 [references/BEF.md](references/BEF.md) 与 [references/PIPELINE.md](references/PIPELINE.md) |
| **品牌防串台** | 仅署 **`半只肥猫`** | 严禁出现 `逻辑黑箱`、`罗辑黑箱`、`胖虎的花房` |

快速开工命令（在 `/Users/leo/Movies/逻辑黑箱/制作工具` 目录运行）：

```bash
p="$HOME/Movies/半只肥猫/项目/本期"
python3 scripts/bef.py init "$p" --profile feimao-bef
python3 scripts/bef.py story "$p" --check
python3 scripts/bef.py story "$p" --mock
python3 scripts/bef.py story "$p" --verify
```
