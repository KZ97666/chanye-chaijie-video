# 七大视觉风格全矩阵与日更防撞风调度手册（2026-12-08 完整版）

本规范与「产业快拆爆款视频」共享同一套 **7 大独立视觉风格库（S1–S7）**，实现日更 3–4 条、甚至一周 7 天天天不重样。

- 标准化起步引擎目录：`~/.gemini/config/skills/产业快拆爆款视频/templates/styles/`
- 风格拟音合成脚本：`~/.gemini/config/skills/产业快拆爆款视频/scripts/sfx_styles.py`
- 6 套对照样片合集：`/Users/leo/.gemini/antigravity/scratch/style-demos-3x/`

## 一、七大视觉引擎速查表

| 编号 | 风格名（调用 ID） | 核心视觉与动效 | 最适配选题 | 模板文件 |
|---|---|---|---|---|
| **S1** | **黑金/多主题数字拆解** (`news-blackgold`) | 黑金研报/电路板/蓝图 + 里程表大数 + SVG 剖面 | 财报硬账、重磅快讯、参数对比 | 原 5 主题组件 |
| **S2** | **浅色 3D 微缩工厂** (`factory-3d`) | 纯白建筑+工业橙、3D 厂房/传送带/机械臂/质检门/筹码塔/中控翻屏 | 供应链全貌、产能扩张、制造龙头 | `factory-3d.html` |
| **S3** | **Vox 纪实桌面拼贴** (`editorial-collage`) | 暖白手撕纸+胶带+蓝图+软木板图钉红线+荧光笔+撕纸揭头条 | 公告掀底牌、隐形冠军调查、商业复盘 | `editorial-collage.html` |
| **S4** | **物理机关/弹珠沙盒** (`physics-sandbox`) | 暖象牙亚克力+咬合齿轮卡死+100弹珠高尔顿钉板+跷跷板弹飞 | 行业洗牌淘汰率、供需缺口涨价 | `physics-sandbox.html` |
| **S5** | **3D 硬件爆炸解剖** (`exploded-hardware`) | Apple 发布会纯白浅银+外壳掀开+5层空中爆炸解剖+BOM拆账合拢 | 芯片/光模块/服务器/机器人拆解 | `exploded-hardware.html` |
| **S6** | **3D 地图与航线推演** (`geo-tactical-map`) | 羊皮纸地形+热力雷达+跨洋航线筛选+3D挤出产值柱拔地而起 | 全球供应链迁徙、出海、区域集群 | `geo-tactical-map.html` |
| **S7** | **微缩桌游/黏土棋盘** (`boardgame-diorama`) | 暖木桌 4×4 黏土棋盘+棋子淘汰加冕+机会卡拍桌+20枚金币叠塔 | 巨头商战、抢地盘、价格战破圈科普 | `boardgame-diorama.html` |

## 二、轮换规则与配音对接
- **日更 3–4 条**：同一天严禁两条同风格，优先按题材从 `S2–S7` 精准匹配，必要时配 `S1` 压轴。
- **接入流程**：照常走 `qc.py` 0 红质检 → `vo_doubao.py` 豆包大壹 3.0 配音与字级时间戳（开头顺延 `0.60s` 给第 0 帧内置封面）→ 用 `sfx_styles.py` 生成对应风格拟音轨并混音至 `-15.2 LUFS`（反转前留 `0.22s` BGM 真空静音）→ 拷贝 `templates/styles/<style>.html` 绑定时间戳字幕与场景，经 `hyperframes render` 渲染并抽帧审片验收。
