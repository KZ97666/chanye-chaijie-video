---
name: 胖虎的花房视频
description: 独立于「半只肥猫 / 产业拆解视频」的趣味财经与手绘视频生产管线，专供「胖虎的花房」使用。横屏 16:9 / 竖屏 9:16 通吃（不限时长，按原文体量自然展开），接入 _video-core 工业流水线与 8 套静态预置全代码引擎（comic-history / rubber-hose / pixel-rpg / isometric-picture-book / ipad-sketch / stick-explainer / marker-paper / sketchnote）+ q-doodle 日更路线 + 豆包 2.0 真人口语女声小何 + 4 拍聊天体 + 干脆收口（「这里是胖虎的花房，下期见。」）+ 合规防串台与防卡死硬护栏。触发词：胖虎的花房、用胖虎做、胖虎视频、胖虎风格、纸偶漫画、搞笑漫画、橡皮管动画、像素RPG、微缩剧场、等距绘本、平板速写、火柴人讲解、速写笔记、马克笔撕纸。
---

# 胖虎的花房 · 趣味财经与手绘工业流水线

## 开工与交片

开工先读[视频制作负面清单](../_video-core/docs/VIDEO-REDLINES.md)与[传播力×深度×惊喜感手册](../_video-core/docs/CREATIVE-EXCELLENCE.md)。新片按[三账号制片流程](../_video-core/docs/DIRECTOR.md)和[口播手册](../_video-core/docs/SCRIPT-PLAYBOOK.md)执行。保留定稿和锁定音轨。禁止图片位移冒充视频、PPT、跨片套版和假口播。旧项目局部修订只处理获准区间。原片只读，脚手架和离线试排另开目录。下方语音命令试排时加 --mock 并指定新目录，未经授权不调用收费服务。

首稿、配音后和交付前分别用 director.py 读台本、时间轴及候选片。发现闪字或异常字时须回听并按原声校准。工具不能验真或替代通看通听。交付记录含来源、平台未验项、合作披露及发布后单变量复盘计划。

优先把一个真实生活选择演出来。让人物拿起、放回或改选，账单与结果在同一空间发生。保留纸感和小何的聊天语气。禁止连续堆叠卡片、用逐字写字替代剧情和靠画风轮换制造差别。四拍是叙事功能，可按情境组合，不要求每段一个版面。

## 一、固定隔离参数

| 项 | 胖虎锁定值 | 隔离与适配说明 |
|---|---|---|
| **画幅与时长** | 默认竖屏 **`9:16`（`1080×1920`, 30fps）**；同步支持横屏 **`16:9`（`1920×1080`）** | `9:16` 避让右 `148px` / 底 `400px`；**不限时长**，短片 4 幕，长片自动按 ~18–24s 切分多幕 |
| **配音与 BGM** | 豆包 2.0 女声小何 `zh_female_xiaohe_uranus_bigtts` (`rate=3`) + **`03-inspired.mp3`** (`vol=0.13`) | 严禁复用 `01-tech-live.mp3`；终片 `-14.5 ~ -16.5 LUFS` |
| **8 套主力全代码引擎** | A 组趣味爆款：`comic-history` / `rubber-hose` / `pixel-rpg` / `isometric-picture-book`<br>B 组暖系手绘：`ipad-sketch` / `stick-explainer` / `marker-paper` / `sketchnote` | **开工仅读 1 份精简速查表**：`~/.gemini/config/skills/_video-core/docs/PANGHU-ENGINES-API.md`（**禁止读 60–97 KB 的 `engine-ref.html` 大源码**）；另保留 `q-doodle`（见 `references/q-doodle-9x16-mode.md`） |
| **专属署名与隔离** | **`这里是胖虎的花房，下期见。`**（说完 `0.5s` 干脆结束） | 零黑金顶栏、零等宽代码字、零「半只肥猫 / 逻辑黑箱 / 卡点 / 硬账 / 排雷三问」等串台词 |

---

## 二、4 拍聊天体结构 + 传播力规范
1. **`【1 聊现象】`**：生活体感/热搜现象切入，**按内容择一**（物件 / 数字 / 场景 / 吐槽），禁用「最近刷到 / 你敢信吗 / 你知道…吗」。
2. **`【2 剥洋葱】`**：生活化视觉隐喻剥开真实商业门道，划清事实边界。
3. **`【3 看门道】`**：清晰可复算数字摆事实，每段口播最多念 **2 个**「亿/万/%」级大数字，其余上屏。
4. **`【4 留余味】`**：大白话干脆点题 + 专属收口 `这里是胖虎的花房，下期见。`。

- **合规与 AI 标识红线**：`script.md` 顶部 frontmatter **必写 `ai_declare:`**（如 `ai_declare: 配音为AI合成（豆包小何）；画面含程序生成动画`），缺失判红；同一视频点名上市公司 ≤2 家、零证券/预测/导流/承诺/涉外对抗词；每 5 条 ≥3 条消费/生活题材，与主号同主体间隔 ≥7 天。详见 `references/传播力与真人感升级.md`。

---

## 三、四关工业流水线

### 关 1 · 聊天体文案 + `qc_panghu.py` 0 红放行
```bash
python3 ~/.gemini/config/skills/胖虎的花房视频/scripts/qc_panghu.py <proj>/script.md
```
必须 **0 红** 放行；黄灯逐条说明「已改」或「保留理由」。

### 关 2 · 一键批量女声配音 + 时间轴 + 自动字幕（1 条命令）
```bash
python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
  --profile panghu --out <proj> --max-chars 14 --keywords "公司名,核心词1,核心词2"
```
（横屏 `16:9` 改 `--max-chars 18`；长片超 210 字自动按句分块、45s 超时 + 3 次重试 + 缓存复用。）

### 关 3 · 一键脚手架 + 写分幕创意 `act01..actNN.js` + 整轨拟音
1. 一键生成工程（自动拷贝静态 `core.js`、对应风格 `engine.js`、`03-inspired.mp3`、28 行 `stage.html`、62 行 `captions.html`、第 0 帧内置封面 `cover.html`、`index.html` 与全部 `actXX.js` 桩文件）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile panghu --style <style_id> --aspect 9x16 \
     --company "<公司名>" --title "<四字上行|四字下行>" --sub "<生活化钩子一句>"
   ```
2. 按 `timeline.json` 写出 紧凑节拍表，再分批编写 `assets/act01.js`..`actNN.js`（**每文件 ≤220 行、单轮最多写 2 个文件**）：
   - 动作、表情、纸偶挥手、RPG 掉血/金币、火柴人脉冲、撕纸翻页精确踩在 `words[].start` 与 `03-inspired.mp3` 的 `VFX.nearestBeat` / `VFX.beatPulse`（已自动注入 `bgm_beats.js`，以本次实测为准）；
   - 如需更灵动的角色骨骼动作，可通过 `hf_toolkit.py lottie-slot` 挂载确定性 `dotLottie` 图层（`window.__hfLottie` 逐帧同步，零静图位移）；**严禁将 HyperFrames Registry 中的欧美暗黑/SaaS 科技积木混入胖虎画风**；
   - 严守画面温暖有趣、手机端最小字号 `≥28px`、与主号零关联。
3. 写 `assets/audio/events.json`（支持 `select / hit / levelup / coin / freeze / save / pop / page_flip / scribble / stamp / boom / chime`）并一键合成整轨 `sfx.wav`（再重跑一次 `scaffold_video.py` 自动挂入 `index.html`，绝不堆几十个 `<audio>` 标签）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/mix_sfx.py \
     --duration <总时长> --events <proj>/assets/audio/events.json --out <proj>/assets/audio/sfx.wav
   ```

### 关 4 · 一键守门 + 最严厉反对者红队质检 + 渲染母带 + 随片交付文案
1. 守门（含行数 ≤260 + 零串台词校验）+ 抽帧拼图 + 洋葱皮轨迹图：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile panghu --snapshot --keyframes
   ```
   用 `read_file` 审看 `<proj>/snapshots/contact-sheet.jpg` 与 `keyframes-ghost.png` 并核查 `assets/captions.js`（终渲染自动启用 M4 最优 `--workers 3`，也可先开 `hyperframes preview <proj>` 拖时间轴复核）。
2. **强制执行审核层 · 负面清单与号主发片一票否决（遵循 `00-global-negative-list.md` 与 `video-adversarial-qc.md`，未过严禁交付）**：自动质检全绿与混音达标只算工程下限；把账号当成你自己的，对照原尺寸抽帧与成片审视：① 第一眼是否像真正有趣的成片而不是工程拼版/PPT 翻页、构图重心与镜头调度是否立得住；② 负面清单与画面/文字/字幕/内容是否零错误、零劈字、零串台；③ 站在号主角度问自己「会不会点发布？」——不会就判 `REWORK` 自行重调复审，或如实报 `HOLD`，绝不硬交。
3. 渲染 30fps MP4 + 自动响度母带 + 导出第 0 帧 `cover.png`（**一次只渲一条**）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/verify_ship.py <proj> --profile panghu \
     --render <proj>/output-panghu-9x16.mp4 --auto-master
   ```
4. **强制随片交付**：成片链接 + 独立 `cover.png` + **1 个主推标题 + 2 个备选标题 + 简短正文导语与 5 个标签**（导语末尾附同款 `ai_declare` 模态说明，提醒后台勾选「含 AI 生成内容」，严禁财经敏感词标签）+ 简明红队自检与返工记录。

---

## 四、稳定出片硬护栏（防断流 / 防 503，全局必守）
1. **单文件 ≤220 行、单轮最多写 2 个文件**：严禁把整片写进单文件 `stage.html`，严禁读取 60–97 KB 的 `engine-ref.html`。
2. **生图服务 503 快速熔断**：使用 `q-doodle` 时若 `image-generator` 返回 `503 UNAVAILABLE`，最多验证 1 次即刻熔断，自动改走 8 套全代码引擎，严禁写上千行 SVG/Python 巨型脚本硬扛。
3. **跨技能任务解耦**：同条指令同时要求「查 IMA + 公众号 + 胖虎视频」时，视频生产用独立子任务隔离执行。
