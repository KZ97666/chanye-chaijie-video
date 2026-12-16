# 七大视觉风格全矩阵与日更防撞风调度手册

本规范供「逻辑黑箱 · 产业快拆（`feimao-short`）」与通用产业拆解共享同一套 **7 大预置视觉引擎（S1–S7）**，实现日更 3–4 条不撞风。

- 静态引擎与 API 速查表：`../_video-core/docs/INDUSTRY-ENGINES-API.md`
- 一键脚手架与混音：`../_video-core/scripts/scaffold_video.py` + `../_video-core/scripts/mix_sfx.py`

## 一、七大视觉引擎速查表

| 编号 | 风格名（调用 ID） | 核心视觉与动效 | 最适配选题 | 引擎文件（`_video-core/engines/`） |
|---|---|---|---|---|
| **S1** | **黑金/多主题数字拆解** (`news-blackgold`) | 黑金研报/电路板/蓝图 + 里程表大数 + SVG 剖面 | 财报硬账、重磅快讯、参数对比 | `news-blackgold.js` |
| **S2** | **浅色 3D 微缩工厂** (`factory-3d`) | 纯白建筑+工业橙、3D 厂房/传送带/机械臂/质检门/筹码塔/中控翻屏 | 供应链全貌、产能扩张、制造龙头 | `factory-3d.js` |
| **S3** | **Vox 纪实桌面拼贴** (`editorial-collage`) | 暖白手撕纸+胶带+蓝图+软木板图钉红线+荧光笔+撕纸揭头条 | 公告掀底牌、隐形冠军调查、商业复盘 | `editorial-collage.js` |
| **S4** | **物理机关/弹珠沙盒** (`physics-sandbox`) | 暖象牙亚克力+咬合齿轮卡死+100弹珠高尔顿钉板+跷跷板弹飞 | 行业洗牌淘汰率、供需缺口涨价 | `physics-sandbox.js` |
| **S5** | **3D 硬件爆炸解剖** (`exploded-hardware`) | Apple 发布会纯白浅银+外壳掀开+5层空中爆炸解剖+BOM拆账合拢 | 芯片/光模块/服务器/机器人拆解 | `exploded-hardware.js` |
| **S6** | **3D 地图与航线推演** (`geo-tactical-map`) | 羊皮纸地形+热力雷达+跨洋航线筛选+3D挤出产值柱拔地而起 | 全球供应链迁徙、出海、区域集群 | `geo-tactical-map.js` |
| **S7** | **微缩桌游/黏土棋盘** (`boardgame-diorama`) | 暖木桌 4×4 黏土棋盘+棋子淘汰加冕+机会卡拍桌+20枚金币叠塔 | 巨头商战、抢地盘、价格战破圈科普 | `boardgame-diorama.js` |

## 二、轮换规则与工业接入
- **日更 3–4 条**：同一天严禁两条同风格，优先按题材从 `S2–S7` 精准匹配，必要时配 `S1` 压轴。
- **接入流程**：`qc.py` 0 红质检 → `vo_batch.py --profile feimao-short` 豆包大壹 3.0 配音与字级时间戳 → `scaffold_video.py --profile feimao-short --style <style_id>` 一键生成分幕骨架 → `mix_sfx.py` 合成整轨拟音与真空静音 → `verify_ship.py --snapshot --keyframes` 红队与号主终审 → `--render --auto-master` 出片。
