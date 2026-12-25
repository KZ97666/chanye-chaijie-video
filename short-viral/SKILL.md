---
name: 产业快拆爆款视频
description: 一站式生成 45–65 秒强钩子、高完播的财经/科技「产业快拆爆款」短视频（默认 3:4 1080×1440，支持 9:16 抖音与 16:9 横屏新闻）。共享 _video-core 工业级流水线与「七大静态预置视觉引擎」（S1 news-blackgold / S2 factory-3d / S3 editorial-collage / S4 physics-sandbox / S5 exploded-hardware / S6 geo-tactical-map / S7 boardgame-diorama），4 幕模块化小文件（每幕 ≤220 行永不断流）+ vo_batch.py 提速配音自动字幕 + scaffold_video.py 一键脚手架 + mix_sfx.py 整轨拟音真空静音 + verify_ship.py 全自动质检渲染。触发词：产业快拆爆款视频、产业快拆、短版产业视频、做个短版爆款、60秒产业快拆、3D微缩工厂风、桌面拼贴风、物理沙盒风、硬件爆炸解剖风、3D地图航线风、微缩桌游棋盘风、日更风格轮换。
---

# 产业快拆爆款视频 · 45–65 秒公域拉新流水线

## 开工与交片

开工先读[视频制作负面清单](../_video-core/docs/VIDEO-REDLINES.md)与[传播力×深度×惊喜感手册](../_video-core/docs/CREATIVE-EXCELLENCE.md)。新片按[三账号制片流程](../_video-core/docs/DIRECTOR.md)和[口播手册](../_video-core/docs/SCRIPT-PLAYBOOK.md)执行。保留定稿和锁定音轨。禁止图片位移冒充视频、PPT、跨片套版和假口播。旧项目局部修订只处理获准区间。原片只读，脚手架和离线试排另开目录。下方语音命令试排时加 --mock 并指定新目录，未经授权不调用收费服务。

首稿、配音后和交付前分别用 director.py 读台本、时间轴及候选片。发现闪字或异常字时须回听并按原声校准。工具不能验真或替代通看通听。交付记录含来源、平台未验项、合作披露及发布后单变量复盘计划。


## 一、短版爆款锁定参数

| 项 | 锁定值 | 说明 |
|---|---|---|
| **目标时长/字数** | **参考 `45–65s`（`200–280 字`，不硬卡时长）** | 仅在主动「只挖一站」做快拆时走本技能；需要完整还原原文则直接走「产业拆解视频」（不限时长） |
| **画幅** | 默认 **`3:4`（`1080×1440`, 30fps）** | 支持 `9:16`（抖音右 148 / 底 440）与 `16:9`（横屏） |
| **配音与响度** | 豆包大壹 3.0 **`rate=5`** · **`-15.0 LUFS`** | 干脆利落又给硬核理解留呼吸；转折需要停顿才切音乐 |
| **七大视觉引擎** | `news-blackgold` / `factory-3d` / `editorial-collage` / `physics-sandbox` / `exploded-hardware` / `geo-tactical-map` / `boardgame-diorama` | **开工仅读 1 份速查表**：`~/.gemini/config/skills/_video-core/docs/INDUSTRY-ENGINES-API.md`；同一天发 3–4 条严禁撞风 |
| **封面与品牌** | `0.00–0.55s` 内置公司名封面 · 尾帧 `0.5s` 干脆结束 | 封面构图、结果证据直给、浅白底 `A→B` 破屏、黑金单色图腾与视觉隐喻参考 [COVER-DESIGN-PLAYBOOK.md](../_video-core/docs/COVER-DESIGN-PLAYBOOK.md)（V2.1，`benchmarks/covers/01–14*.jpg`，避开蓝紫光污染与左上置顶遮字）；仅署 **`逻辑黑箱`**（已与「半只肥猫」解绑）；严禁 `半只肥猫 / 胖虎的花房 / 快拆 / 产业快拆 / 60S / 产业拆解` 等串台或废标签 |

---

## 二、只解释一件事（45–65 秒强钩子与惊喜感 4 拍节奏）

跟拍保留 source.txt，按口播手册填跟拍卡，开工前先填 [CREATIVE-EXCELLENCE.md](../_video-core/docs/CREATIVE-EXCELLENCE.md) 的 6 格蓝图：
1. **`0–3s` 切身反差钩子**：用一句具体事实、反常识数字或现场动作破冰，零背景铺垫、零生僻术语，让陌生观众 3 秒内冒出「为什么？」。
2. **`3–20s` 第一重实证兑现**：用动态物理/拆账/剖面在 15 秒内交出第一个可复算差额，每个大数 3 秒内跟人话标尺翻译。
3. **`20–42s` 反转掀底牌（Hero Wow Shot）**：先留 **`0.22–0.28s` 真空静音 + 实录物理重击拟音**，再用全片最惊艳的 1 个标志性视觉镜（如暖纸原件高亮 / 3D 爆炸剖面 / 弹珠淘汰 / 地图航线挤出）推翻直觉或亮出反例。
4. **`42–58s` 边界与饭桌复述句**：交代成立条件，给 **1 句 ≤20 字能拿去跟朋友转述的判断**，结尾保留“我是逻辑黑箱。”干脆收口。

禁求赞、承诺收益、买卖建议和导流。标题和封面明确主体，首句给新信息。前后数字同口径。封面、配音及品牌与 BEF 正片分开。

## 三、四关工业流水线

### 关 1 · 跟拍卡 + 短版脚本 + `qc.py --tier short` 0 红放行
- 必跑质检（原创稿省略 --source 及其路径，跟拍稿必须带 `--source`）：
  ```bash
  python3 ~/.gemini/config/skills/产业快拆爆款视频/scripts/qc.py <proj>/script.md --tier short --brand heixiang --source <proj>/source.txt
  ```

默认离线试排。仅在已获计费授权时把 --mock 换成 --allow-paid-tts。新配音固定为大壹 3.0，不得自动切回 2.0。

### 关 2 · 一键提速配音 + 时间轴 + 自动字幕（1 条命令）
```bash
python3 ~/.gemini/config/skills/_video-core/scripts/vo_batch.py <proj>/script.md \
  --profile feimao-short --mock --out <proj> --max-chars 14 --keywords "公司名,核心词1,核心词2"
```
- 一次输出 `seg1..segN.mp3`、全局对齐的 `assets/audio/timeline.json`（含建议分幕）与自动断句高亮的 `assets/captions.js`。

### 关 3 · 一键脚手架 + 写 分幕动效 `act01..actNN.js` + 整轨拟音
1. 一键生成工程骨架（自动拷贝静态引擎、BGM、内置封面、薄壳 `stage.html`、字幕层与 `index.html`）：
   ```bash
   python3 ~/.gemini/config/skills/_video-core/scripts/scaffold_video.py \
     --proj <proj> --profile feimao-short --style <style_id> --aspect 3x4 \
     --company "<公司名>" --title "<四字上行|四字下行>" --sub "<反差事实一句>"
   ```
2. 按 `timeline.json` 写出 按动作列出的节拍表，再分 2 轮（**每轮最多写 2 个文件**）完成 `assets/act01.js`..`actNN.js`（**每文件 ≤220 行**）：
   - 切点跟随信息变化和主体动作。用 words[].start 定位后复听。不要在读数时硬切，也不要用空镜和装饰补拍数。
   - 画面极简少字（单标签 3–6 字），严禁复述口播。
3. 写 `assets/audio/events.json` 并一键合成整轨 `sfx.wav` + 按需留停顿（完成后重跑 `scaffold_video.py` 自动挂载音频，已有 `act*.js` 自动保留不覆盖）：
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
2. **强制执行审核层 · 负面清单与号主发片一票否决（遵循 `00-global-negative-list.md` 与 `video-adversarial-qc.md`，未过严禁交付）**：自动质检全绿、BGM 压下来只算技术下限；把账号当成你自己的，对照原尺寸抽帧与成片逐项审视：① 观众第一眼是否仍有**「PPT 套黑底」工程感**、**构图重心失衡**或**镜头调度像翻页**；② 负面清单与画面/文字/字幕/内容是否零错漏、零劈字、零小字；③ 问自己「如果这是我的号，我会不会点发布？」——不会就判 `REWORK` 立刻返工重调并复审，或如实报 `HOLD`，绝不带着工程感交片。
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
