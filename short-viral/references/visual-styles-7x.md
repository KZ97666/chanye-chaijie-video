# 七大视觉风格全矩阵与日更防撞风调度手册（2026-12-08 完整版）

本矩阵将原「黑金新闻数字风」与 **6 套全新精美高完播视觉引擎** 统一收编为 **7 大独立视觉风格库（S1–S7）**——无论**一天连发 3–4 条**，还是**一周 7 天天天日更**，每条视频都能做到视觉完全不重样。

所有 7 套风格共享同一套底层铁律：
- **豆包 Seed-TTS 2.0 配音 + 字级时间戳精准踩点**（`-15.0 LUFS`，核心反转前留 `0.22–0.28s` BGM 真空静音）
- **手机端可读性红线**：默认 `3:4 (1080×1440, 30fps)`，最小字号 `≥28px`，单行大字幕 `44–48px`（≤14 字）
- **第 0 帧内置高冲击封面 (`0.00–0.60s`)** + 独立 `cover.png`（主体公司名醒目落中间 `1080×1080` 安全区）
- **去无效标签 + 双账号联动**：严禁出现 `快拆 / 60S / 产业拆解` 等废标签；默认右上角 `半只肥猫`、左下角 `逻辑黑箱`（上下不重复）

---

## 一、七大视觉引擎总览与题材适配表

| 编号 | 风格名（调用 ID） | 视觉气质与主色板 | 标志性动态引擎（彻底告别 PPT） | 最适配选题 | 模板路径（位于 `产业快拆爆款视频/templates/styles/`） |
|---|---|---|---|---|---|
| **S1** | **黑金新闻数字风**<br>`news-blackgold` | 电视新闻黑金壳<br>`#0B0E14` + `#D4AF37` + `#E11D48` | 里程表滚轮大数、SVG 剖面电流、Lower Third 新闻条、暖纸公告插卡 | 财报反差、重磅快讯、硬账对比 | 见 `references/news-broadcast-pack.md` |
| **S2** | **浅色 3D 微缩工厂**<br>`factory-3d` | 高明度纯白 + 工业橙 + 液冷蓝<br>`#F4F6F9` + `#F26419` + `#0EA5E9` | 3D 锯齿厂房、过热机房、3D 传送带+机械臂+6灯质检门、20枚橙色筹码塔砸落、中控台插卡全墙翻色 | 供应链全貌、产能扩张、制造龙头、工艺流程 | `factory-3d.html` |
| **S3** | **Vox 纪实桌面拼贴**<br>`editorial-collage` | 暖白档案纸 + 牛皮纸 + 荧光黄/红<br>`#F2ECE0` + `#1A1917` + `#FDE047` + `#DC2626` | 俯拍大桌面推拉、手撕边档案卡、胶带、蓝图机柜、半调网点画红叉、软木板图钉红线破案、撕纸揭头条、荧光笔实时划重点 | 公告掀底牌、隐形冠军调查、商业复盘、真假澄清 | `editorial-collage.html` |
| **S4** | **物理机关 / 弹珠沙盒**<br>`physics-sandbox` | 暖象牙磨砂亚克力 + 黄铜/珊瑚/翠绿<br>`#F8F4EC` + `#E85D3F` + `#10B981` + `#2563EB` | 模拟表盘爆表、真实齿比咬合齿轮冒火花卡死、**60Hz 预模拟 100 弹珠高尔顿钉板淘汰赛**、**跷跷板天平重块砸落弹飞对手** | 行业淘汰洗牌、供需缺口涨价、技术路线碾压 | `physics-sandbox.html` |
| **S5** | **3D 硬件爆炸解剖**<br>`exploded-hardware` | Apple 发布会纯白浅银 + 钛金 + 铜 + 蓝<br>`#F4F6F9` + `#0F172A` + `#D97706` + `#0284C7` | 铝合金外壳半透明掀开、**5 层精密硬件空中爆炸拆解**（顶盖/UQD快接头/铜冷板通液/算力主板/CDU）、纤细引线标注、BOM 拆账与磁吸合拢 | 硬核制造、芯片/光模块/服务器拆解、精密零部件国产替代 | `exploded-hardware.html` |
| **S6** | **3D 地图与航线推演**<br>`geo-tactical-map` | 羊皮纸地形 + 战术海图 + 信号橙/翠绿<br>`#DAE6F0` + `#F2EFE6` + `#E85D3F` + `#059669` | 地图镜头飞跃推拉、热力雷达波、跨洋候选航线淘汰 vs 主干航线锁定、**3D 挤出摩天产值柱拔地而起** | 全球供应链迁徙、出海路线、算力/能源/矿产版图、区域产业集群 | `geo-tactical-map.html` |
| **S7** | **微缩桌游 / 黏土棋盘**<br>`boardgame-diorama` | 暖木桌 + 柔光黏土浅绿/珊瑚/金<br>`#EFE7D8` + `#C7E8CA` + `#F27457` + `#F59E0B` | 4×4 等距厚实黏土棋盘、小机房冒蒸汽、16 枚黏土棋子入场淘汰弹飞 + 戴金皇冠占领高地、**机会卡拍桌 + 20 枚金币叠高塔** | 巨头商战、行业抢地盘、价格战、生态并购破圈科普 | `boardgame-diorama.html` |

---

## 二、日更 3–4 条 & 周更 7 天防重样轮换策略

1. **按题材精准优先匹配**（有强视觉对应时先按题材选）：
   - 硬件零部件 / 服务器 / 芯片 / 机器人拆解 → 首选 **`S5 (3D 硬件爆炸解剖)`**
   - 全球供应链 / 产能版图 / 区域对比 / 出海 → 首选 **`S6 (3D 地图航线推演)`**
   - 行业洗牌 / 淘汰率 / 供需涨价 → 首选 **`S4 (物理机关弹珠沙盒)`**
   - 巨头商战 / 竞争格局 / 生态抢地盘 → 首选 **`S7 (微缩桌游棋盘)`**
   - 公告拆穿 / 财报疑点 / 隐形冠军深挖 → 首选 **`S3 (Vox 纪实桌面拼贴)`**
   - 工厂产能 / 产线流程 / 制造龙头 → 首选 **`S2 (浅色 3D 微缩工厂)`**
   - 紧急重磅财报硬账 / 新闻速评 → 首选 **`S1 (黑金新闻数字风)`**
2. **一天发 3 条 / 4 条硬规则**：同一天严禁出现两条同风格，按上面匹配自动错开（如早间 `S2/S5` + 午间 `S3/S6` + 下午 `S4/S7` + 晚间 `S1`）。
3. **一周 7 天轮换**：可直接按 `S2 → S3 → S4 → S5 → S6 → S7 → S1` 完整循环，整周主页视觉极度丰富高级。

---

## 三、配套定制拟音（`sfx_styles.py`）与 BGM 推荐配方

调用共享拟音器：
```bash
python3 ~/.gemini/config/skills/产业快拆爆款视频/scripts/sfx_styles.py \
  --style <factory-3d|editorial-collage|physics-sandbox|exploded-hardware|geo-tactical-map|boardgame-diorama> \
  --duration <总秒数> \
  --events assets/audio/events.json \
  --out assets/audio/sfx.wav
```

| 风格 | 推荐 BGM | 招牌 Foley 拟音组合 |
|---|---|---|
| **S2 · 3D 微缩工厂** | `03-inspired.mp3` | `whoosh / click / chime / chip_stack / boom / chord` |
| **S3 · 纪实桌面拼贴** | `01-tech-live.mp3` | `rip / stamp / marker / click / boom / chime` |
| **S4 · 物理机关沙盒** | `03-inspired.mp3` | `click / thud / marble_cascade / chime / boom / whoosh` |
| **S5 · 3D 硬件爆炸** | `01-tech-live.mp3` | `whoosh / click / radar_ping / chime / boom / chord` |
| **S6 · 3D 地图航线** | `02-the-complex.mp3` | `whoosh / radar_ping / chime / boom / chord` |
| **S7 · 微缩桌游棋盘** | `03-inspired.mp3` | `wood_tap / whoosh / chime / boom / coin_cascade / chord` |

---

## 四、已存档 6 套完整样片对照（随时回看）
- 样片合集目录：`/Users/leo/.gemini/antigravity/scratch/style-demos-3x/`（`demo1`–`demo6` 含 MP4 成片与独立封面 PNG）
- 标准化起步模板：`~/.gemini/config/skills/产业快拆爆款视频/templates/styles/`
