---
name: 半只肥猫3D视频
description: 做半只肥猫的视频、给半只肥猫做一期、半只肥猫短片、3D 视频、样片、续做或审片。默认 feimao-3d 六期黑棚流程，不按片长切快拆。仅指定商业正片时用 feimao-bef。非视频写作、单纯提及或其他账号不触发制作。
---

# 半只肥猫 · 英伟达三期与昇腾三期对照制作

## 新对话先分清任务

- 「做一期半只肥猫的视频」默认横版 feimao-3d。没有选题先查当前材料，仍缺才只问选题。无需复述工具、声音、比例、参考片、验收标准和分工。明确商业正片才转第四节。feimao-short 和 feimao-full 都属于其他账号。
- 用户只要分析、文案、审片或局部修改时只做所请范围。续做读取已有制作单、原声与进度，检查变化部分。由 Antigravity 负责全流程制作与红队质检，原图与样片在对话中直接展示给用户（owner）口头确认放行，不再依赖 Codex 或本地 JSON 签收文件阻断。
- 新横版先执行 `python3 "$HOME/.gemini/config/skills/_video-core/scripts/feimao_start.py"`。预检只核对配置、依赖与母版路径，实际画面仍须另外检查。

## 开工与交片

半只肥猫新片成片总时长不超过 5 分钟（300 秒），从首帧到片尾全计。三分多钟、四分多钟都可以，没有最低时长。讲完整就收尾，不凑时长，不加速配音，不删关键证据。适用于常规片与商业正片，旧片与等时局部修订保持原长。

开工先读[六期标杆与逐镜验收](../_video-core/docs/FEIMAO-SIX.md)，按材料、动作、手机三类证据查本地母版。再读[视频制作负面清单](../_video-core/docs/VIDEO-REDLINES.md)、[创意手册](../_video-core/docs/CREATIVE-EXCELLENCE.md)、[导演流程](../_video-core/docs/DIRECTOR.md)、[口播手册](../_video-core/docs/SCRIPT-PLAYBOOK.md)与[半只肥猫文案心法与人格指南](references/COPYWRITING.md)。生图与配音先确认授权和计费。原稿、认可版和原音只读，试排 --mock 使用新目录。

### 先看六期原图，停用 Blender、Cycles 与 D1
1. 实物查证并列五项可见特征。先按六期标准填 visual-plan.json，执行 feimao_review.py --project "$proj" --design 检查分镜、文字、动作、封面和复用计划。用本期官方照片、手册或授权拆解查结构，用六期同类原图校验加工纹理、材料反差、密度与接触阴影。生成图不作事实依据。
2. 先挑最难镜头，优先使用 Antigravity 内置生图做完整无字黑棚写实底材，或选授权实物素材。确认无新增费用，禁止方块拼接。原尺寸和 360 宽与标杆并排，在对话中展示给用户确认后再扩展素材，失败只重做对应底材。
3. **先做 3 秒真动作（默认全自动 Google Flow 首尾帧图生视频）**：核心硬件动作镜头（4 分钟片推荐 12–16 条、占比 35%–50%，任意连续非视频段 ≤18 秒，纯算账段不硬塞无关视频）统一走[Google Flow 首尾帧真运动流水线](../_video-core/docs/FEIMAO-FLOW-I2V.md)——由 Antigravity `browser` 子代理全自动操作已登录的 `https://flow.google.com/`（使用用户现有套餐自带月度 Flow 积分，0 额外花费，默认 `Veo 3.1 - Lite`，复杂首尾帧可选 `Omni 1.2 Flash`，绝不购买积分或调外部付费 API），把审过关的无字黑棚写实首/尾帧转成真运动 `.mp4`，经 `prep_flow_clip.py` 双画幅标准化（`feimao-3d` 16:9 30fps / `feimao-bef` 4:3 24fps 纯黑羽化融边）后挂入 HyperFrames Track 1（`actNN.js` 对应时段 `g.clearRect` 透出，仅叠柔和暗幕与最多 1 组无框大字，渲染前必跑 `--verify-html`）。数据/账本/局部巡检段用 HyperFrames + STUDIO 逐帧演算承接。彻底禁止在静图上只叠几道光流/扫光/呼吸光假动，禁止平移静图，禁止擅自回退 Blender/Cycles/Three.js 塑料素模。
   即便任务写了「真 3D、工业拆解、液冷」也遵守此顺序。历史引擎和其他账号手册不能覆盖本规则。
4. 取消 Codex 审片与三道本地 JSON 签收文件阻塞，改为由用户（owner）在对话中直接审看口头放行。样片阶段运行 `feimao_review.py --project "$proj" --pilots`（仍强检三支样片原生 1080p30、含原声、互不重复与真运动无假动），用户确认后即铺其他分幕。全片素材与脚本齐备后运行 `--release` 核对本版工程与真运动，最后通过 `verify_ship.py` 渲染母带。

首稿、配音后、交付前分别核对台本、时间轴及候选片。1080p 横版标题至少 96 px、核心数 128 px、辅助字 60 px、单行字幕 60 px（`PingFang SC Medium 500` + `1.6px` 细描边轻投影，单行 `≤15–16 字`，禁 800/900 伪粗发胀）。先在 360 宽读一遍，再查原帧和 3∶4 裁切。封面选本期专属主物和留白，至多两行共 16 字，主标与主硬件严格锁死居中 3:4 安全区（`x=621–1299`），默认 15 帧、绝不超过 18 帧；**3D 硬件拆解封面优先采用原生一体化黑棚 CGI + 拉丝金属银白/单色发光立体大字**（三大视觉抓手按题选一：**① 爆炸掀盖剖面/机械探头拆解、② 硬件拟人化黑色幽默双关、③ 巨型三层悬浮拆解 + 3D 小人 1:20 比例尺**，不加可爱涂鸦；**强调字色不写死，按本期 3D 硬件真实物理光或视频主光动态提取 1 个核心色——同专题保持统一，独立新题随物换色**），出图后必做逐字原图零错字与 3:4 实裁零切边验收。覆盖不清先减字。字幕不动已认可原声。封面完整方法与参考图查阅 [COVER-DESIGN-PLAYBOOK.md](../_video-core/docs/COVER-DESIGN-PLAYBOOK.md)（V2.2，重点对标 `07/08/13/15/16` 与私库 `feimao-host/cover_masters/`，禁彩虹多色圈、蓝紫光污染与静态死板摆拍；以 `FEIMAO-SIX.md` 规范为准，不机械套版）。

六期母版只用于比较。接口见[引擎说明](../_video-core/docs/FEIMAO-3D-ENGINES-API.md)。图像素材、机理动作、手机排版与原声分别验收，任何一项不及标杆就退回对应工序。

## 一、独立隔离参数与 v9.0 锁定值

| 项 | 半只肥猫 v9.0 锁定值 | 说明 |
|---|---|---|
| **默认画幅与时长** | **`16:9`（`1920×1080`, 30fps）· 含封面、停顿及片尾最多 5 分钟，无最低时长** | 节奏紧凑零注水；字幕 `60px PingFang SC Medium 500` 无框居中 + 细描边轻投影（片尾 4 秒零字幕），单行 `≤15–16 字` |
| **默认主引擎** | **Google Flow 真运动（Veo 3.1-Lite / Omni 1.2 Flash）+ black-studio-cinema.js** | 核心硬件镜头全自动由 `browser` 子代理走已登录 Flow 月度积分生成真运动底片（0 额外费）挂 Track 1，透明 Canvas 叠极简大字并保留 4 秒统一 IP 片尾 |
| **永久品牌片尾资产** | `_video-core/brands/feimao/feimao_outro_4s.mp4`（3D 小人 × 硅晶圆猫徽标）+ `outro_sfx.wav` | `scaffold_video.py` 一键自动拷贝并硬锁接入最后 `4.00s`（缺失由 `verify_ship.py` 直接 error 拦截，严禁自造片尾） |
| **默认主声纹（H1）** | **豆包 3.0 · 刘飞 3.0**（`--profile feimao-3d` · `rate=0` · `-15.0 LUFS`） | 棚录 EQ + `TTS_PRONUNCIATION_MAP` 纠偏 + `--audit-words auto` 切片抽听；新片固定刘飞，不自动切换音色 |
| **混音** | 依动作设计机械声与环境声，解释处让出人声 | 逐段试听，拟音、变奏及停顿无数量要求 |
| **品牌与防串台** | 仅署 **`半只肥猫`**（可选弱角标 + 锁定 4 秒金属片尾） | 严禁出现 `逻辑黑箱`、`胖虎的花房`、`产业快拆`、`60S` |

---

## 二、v9.0 四关电影工业流水线

### 关 1 · 找准冲突、写活人味台本（遵循 `references/COPYWRITING.md`）
1. 先按 [半只肥猫文案心法与人格指南](references/COPYWRITING.md) 破题：不止看“技术能不能做”，再追一层**利益（谁掏钱/谁担险）与人性（具体人的处境与两难）**；保留让观众想不通、可猜错的探索空间，有真争议时把正反双方最硬的理由都摊上桌，严禁“假情绪狠话”和固定套路模板。
2. 遵循**底稿归审计、嘴巴归活人**：核准事实、精确小数点与边界条件留底稿和屏幕角注，口播讲量级与人话换算，戒掉“一二三”公文提纲腔，允许情绪高低起伏与长短句呼吸感。对照前两期首句与切口，避免重复起手式。
3. 用实际读速排正文，单机制可以缩短，完整论证不硬卡。范围、分数和单位口语化，核对技术名词与日期。跑 `python3 ~/.gemini/config/skills/产业拆解视频/scripts/qc.py <proj>/script.md --tier long --brand feimao`（跟拍稿另加 `--source`），并在初版、离线试排和取得原声后运行 `python3 "$HOME/.gemini/config/skills/_video-core/scripts/director.py" "$proj" --profile feimao-3d`。估时偏长先精简，禁止靠改语速、压缩阅读时间、砍片尾过关。

### 关 2 · 读音、时间轴与关键动作验证
1. 优先沿用已确认原声。新稿仅在新目录离线试排，以下命令使用 --mock，不生成正式配音。用户已明确授权本期付费时，才在正式工作副本将 --mock 换成 --allow-paid-tts。不能把试排音轨送审。
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
     --mock --profile feimao-3d --out <proj> --max-chars 18 --keywords "<主体词,核心词>" --audit-words auto
   ```
   - --mock 为静音估时，不能验发音。取得正式原声后必查 `PRONUNCIATION AUDIT` 输出（零 `SYMBOL-RISK`，新品牌异体字/生僻词逐个核验 `assets/audio/audio_audit/` 切片确认零错音），并人工复查 `assets/captions.js` 零劈字。
2. 如需音量包络，限于辅助校时，不得用来生成呼吸光冒充主体动作。
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/audio_envelope.py <proj> --fps 30
   ```
3. 先在新目录写 visual-plan.json 并核对最难镜头原图，再生成工程骨架。脚手架自动接入锁定片尾。
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-3d --style black-studio-cinema --aspect 16x9 \
     --company "<主体名>" --title "<主体|短问句>" \
     --series-color "<本集主色Hex>"
   ```
4. 仅同系列封面增加 --series-tag 并与制作单 series 一致。独立选题按本期留白决定上下位置。按 visual-plan.json 的 plate 相对路径预加载。补录新底材时调用 STUDIO.preloadImages 显式登记，封面和正文分开。每段登记动作、结果与来源。

### 关 3 · Google Flow 真运动底片入库 + 无框分幕编排 `act01..actNN.js` + 电影混音
1. **核心硬件镜头全自动生成真运动底片**（完整 SOP 见 [FEIMAO-FLOW-I2V.md](../_video-core/docs/FEIMAO-FLOW-I2V.md)）：
   - 将通过原图审的无字黑棚写实首帧（及可选尾帧）暂存至会话 `browser_sandbox/uploads/`，派 `browser` 子代理（默认 `flash`）全自动操作 `https://flow.google.com/`（`模式→影片→影格`，`16:9`，默认 `Veo 3.1 - Lite`，高难首尾帧切 `Omni 1.2 Flash`）生成并择优下载 `.mp4`；
   - 运行 `python3 "$HOME/.gemini/config/skills/_video-core/scripts/prep_flow_clip.py" <raw.mp4> --profile feimao-3d --out <proj>/assets/clips/flow_XX.mp4 --start <t0> --thumbs <proj>/review/flow_thumbs`（4:3 商业正片传 `--profile feimao-bef`，默认纯黑 56px 羽化融边，非纯黑背景传 `--fit cover`），先看首/中/尾抽帧确认零畸变、零伪字、纯黑底，再写入 `index.html` Track 1；渲染前必跑 `--verify-html <proj>/index.html` 核验零缺片、零帧率错配、零尾帧冻结。
2. 按章节分幕编写 `assets/act01.js..actNN.js`（**单文件 ≤220 行、单轮最多写 2 个文件**）：
   - 在 Flow 真运动视频时间窗内必须调用 `g.clearRect(0, 0, S.W, S.H)` 透出底层 Track 1 视频（严禁 `S.clearBlack(g)` 遮挡），**仅允许叠柔和暗幕 + 最多 1 组极简无框大字/核心数**（禁细圆环、多线框、红框清单）；
   - 需要多少真运动/写实镜头由口播与实物决定，禁止用三四个画面循环铺片。每 30 秒检查主体视角、环境、构图与新证据。
   - 0.8 秒内起动，1 秒无结构推进列入复核，每 2 秒有可解释的状态变化，一个状态段最长 4 秒，同一具体背景机位连续最多 6 秒，切离后至少 30 秒才可用新画面重返该环境。原底图与原视频禁止回放。换字、明暗闪烁、扫光、静图推拉、死图飘光均不计动作。
   - STUDIO.drawText 默认居中。非视频段用 S.drawPlate 或多状态写实图配合实质机理/放大镜演算。检查片尾 feimaoOutro 是否完整加载。
   - 严格遵循 `ANTI-PPT-AND-QUALITY-SPEC.md`：零圆角对比双卡、零三列 KPI 盒、零左竖线大纲母版、零扁平线框流程图、零低模 3D、零闪黑切镜；
   - 根据工艺动作决定构图，关键变化对准 timeline.json 的旁白锚点。
   - 硬件高光叠字必配 `S.drawTopBotScrim` / `S.drawSideScrim`。
3. 拟音精确对应机械动作，音乐在读数与推理处让位，outro_sfx.wav 对准片尾。按需用 hf_toolkit.py beats 读实际成品音乐，检查重拍不抢单位。

### 关 4 · 静态反 PPT 守门 + 红队 24+ 帧原图/洋葱皮复核 + 串行候选渲染 + 两遍响度母带
1. 使用 verify_ship.py 预检，并独立看原图和小屏。预检不构成验收。
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile feimao-3d --snapshot --keyframes
   ```
   （封面多版对比可用 `hf_toolkit.py compare`，终渲染前可开 `hyperframes preview <proj>` 拖时间轴验高潮卡点。）
2. 抽取 **24–36 帧**覆盖封面、每一幕高密数据/机理帧、切点边界（核查 **0 黑屏帧**）与锁定 4 秒片尾，先看 `contact-sheet*.jpg` 与 `keyframes-ghost.png`，**再至少 `read_file` 直看 4 张原尺寸 PNG 单帧**（严查亮底压字、警戒线碰撞、滚轮串位、PPT 边框残影与跨集撞版）。**同时执行「负面清单执行审核 + 号主发片一票否决审」**：自动质检全过与 BGM 压低只算工程下限，必须把账号当成自己的，从观众第一眼观感核查是否仍有**「PPT 套黑底」工程感**、**构图重心失衡**或**镜头调度呆板像翻页**；自己不敢点发布则一律判 `REWORK`（重调复审）或 `HOLD`（如实报阻塞与升级建议），绝不带着工程感交片。
3. 确认审片版本后按 30 fps 串行渲染到新候选，原件只读。
   ```bash
   python3 "$HOME/.gemini/config/skills/_video-core/scripts/verify_ship.py" "$proj" --profile feimao-3d --auto-master --render "$proj/output-raw-16x9.mp4"
   ```
4. 检查自动母带报告，已达标不重复处理。需要时使用两遍线性 `loudnorm` 校准至 `-15.0 LUFS / ≤ -1.5 dBTP`（`-c:v copy -movflags +faststart`），同步导出 `cover.png`（16:9）与居中裁切 `cover-3x4.png`，复核抽帧和整片后按固定格式交付（单行 `标题 + 5 个去财经敏感词标签` + 简明红队自检与返工记录）。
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
| **封面与首尾** | **首帧 12 帧内置封面（`0.5s`）+ 末尾硬锁 4 秒统一 IP 片尾** | `cover_dur=0.10s`，末尾由 `bef_media.py` 自动强制拼接 `_video-core/brands/feimao/feimao_outro_4s_4x3_24fps.mp4`（3D 小人 × 硅晶圆猫徽标，片尾零字幕，严禁每期自造片尾）；字幕统一走 `PingFang SC Medium` ASS（`PlayResY=1440, Fontsize=92, Bold=0`，单行 `≤15 字`）；封面为真人+3D小人原创脑洞同框 + 笔刷艺术字，详见 [references/BEF.md](references/BEF.md) |
| **配音与响度** | **豆包 3.0 · 刘飞 3.0（`--profile feimao-bef` · `rate=0`）· `-15.0 LUFS`** | 固定半只肥猫刘飞 3.0 原速，禁止回退 2.0 或大壹 3.0；默认离线试排，付费合成需明确授权 `--allow-paid-tts` |
| **编导与画面** | **禁套固定视觉与文案模板 · 口播遵循 [COPYWRITING.md](references/COPYWRITING.md) · `return` / `layers` 2 种叙事框架 + B＋E＋F 人物 + 六期写实素材与动态机制拆解** | 完整手册见 [references/BEF.md](references/BEF.md) 与 [references/PIPELINE.md](references/PIPELINE.md) |
| **品牌防串台** | 仅署 **`半只肥猫`** | 严禁出现 `逻辑黑箱`、`罗辑黑箱`、`胖虎的花房` |

快速开工命令（在 `/Users/leo/Movies/逻辑黑箱/制作工具` 目录运行）：

```bash
p="$HOME/Movies/半只肥猫/项目/本期"
python3 scripts/bef.py init "$p" --profile feimao-bef
python3 scripts/bef.py story "$p" --check
python3 scripts/bef.py story "$p" --mock
python3 scripts/bef.py story "$p" --verify
```
